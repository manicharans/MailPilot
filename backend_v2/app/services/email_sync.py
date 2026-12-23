from datetime import datetime

from sqlalchemy.orm import Session

from app.models import Email, SyncState, Task
from app.services.gmail_service import (
    fetch_recent_emails,
    fetch_all_inbox_emails,
    get_current_history_id,
    get_gmail_history,
    get_gmail_service,
    execute_with_retry
)
from app.services.ai_service import analyze_email
from app.services.task_intelligence import (
    create_tasks_from_email,
    match_completed_tasks
)
from googleapiclient.errors import HttpError




def process_email_batch(
    db: Session,
    emails: list,
    commit: bool = True
):
    inserted = 0
    updated = 0
    analyzed = 0
    analysis_failed = 0
    skipped_analysis = 0

    processed_records = []

    try:
        for email_data in emails:
            email_data = email_data.copy()
            label_ids = email_data.pop("label_ids", None)

            existing_email = (
                db.query(Email)
                .filter(Email.id == email_data["id"])
                .first()
            )

            if existing_email:
                email_record = existing_email

                for key, value in email_data.items():
                    setattr(email_record, key, value)

                updated += 1
            else:
                email_record = Email(**email_data)
                db.add(email_record)
                db.flush()
                inserted += 1

            if label_ids is not None:
                email_record.archived = "INBOX" not in label_ids
                email_record.starred = "STARRED" in label_ids
                email_record.trashed = "TRASH" in label_ids
                email_record.deleted = False
                email_record.is_read = "UNREAD" not in label_ids

            if not email_record.summary:
                try:
                    analysis = analyze_email(
                        sender=email_data["sender"],
                        subject=email_data["subject"],
                        body=email_data["body"],
                        email_date=email_data.get("email_date")
                    )

                    email_record.category = analysis["category"]
                    email_record.priority = analysis["priority"]
                    email_record.summary = analysis["summary"]
                    email_record.action_items = analysis["action_items"]
                    email_record.deadlines = analysis["deadlines"]
                    email_record.scheduled_events = analysis["scheduled_events"]
                    email_record.historical_dates = analysis["historical_dates"]
                    email_record.reply_required = analysis["reply_required"]
                    email_record.context = analysis.get("context", {})

                    analyzed += 1

                except Exception as error:
                    print(
                        f"AI analysis failed for email "
                        f"{email_data['id']}: {error}"
                    )
                    analysis_failed += 1
            else:
                skipped_analysis += 1

            processed_records.append(email_record)

        # Phase 1: Create tasks from all processed emails.
        for email_record in processed_records:
            create_tasks_from_email(db, email_record)

        # Phase 2: Match confirmation emails against pending tasks.
        for email_record in processed_records:
            match_completed_tasks(db, email_record)

        if commit:
            db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "total_fetched": len(emails),
        "inserted": inserted,
        "updated": updated,
        "analyzed": analyzed,
        "analysis_failed": analysis_failed,
        "skipped_analysis": skipped_analysis
    }


def process_deleted_emails(db: Session, message_ids: list):
    deleted_count = 0

    try:
        for message_id in set(message_ids):
            email_record = (
                db.query(Email)
                .filter(Email.id == message_id)
                .first()
            )

            if email_record and not email_record.deleted:
                email_record.deleted = True
                email_record.trashed = False
                deleted_count += 1

        db.commit()

    except Exception:
        db.rollback()
        raise

    return deleted_count


def get_gmail_sync_state(db: Session):
    return (
        db.query(SyncState)
        .filter(SyncState.id == "gmail")
        .first()
    )


def save_gmail_sync_state(db: Session, history_id: str):
    state = get_gmail_sync_state(db)

    if not state:
        state = SyncState(id="gmail")
        db.add(state)

    state.history_id = str(history_id)
    state.last_synced_at = datetime.utcnow()

    db.commit()

    return state

def save_recovery_progress(
    db: Session,
    page_token,
    recovery_history_id,
    in_progress=True
):
    state = get_gmail_sync_state(db)

    if not state:
        state = SyncState(id="gmail")
        db.add(state)

    state.recovery_page_token = page_token
    state.recovery_history_id = str(recovery_history_id)
    state.recovery_in_progress = in_progress

    db.flush()
    return state

def complete_recovery(db: Session, recovery_history_id):
    state = get_gmail_sync_state(db)

    if not state:
        raise RuntimeError("Gmail sync state not found.")

    state.history_id = str(recovery_history_id)
    state.last_synced_at = datetime.utcnow()

    state.recovery_page_token = None
    state.recovery_history_id = None
    state.recovery_in_progress = False

    db.flush()
    return state


def reanalyze_pending_emails(
    db: Session,
    limit: int = 10,
    force: bool = False,
    offset: int = 0
):
    """
    Reanalyse existing emails and recover missing tasks.

    Existing task statuses are preserved.
    Duplicate tasks are not created.
    """

    query = db.query(Email).filter(
        Email.body.isnot(None),
        Email.body != ""
    )

    if not force:
        query = query.filter(
            (Email.summary.is_(None)) |
            (Email.summary == "")
        )

    total_available = query.count()

    emails = (
        query
        .order_by(Email.id)
        .offset(offset)
        .limit(limit)
        .all()
    )

    analyzed = 0
    failed = 0
    tasks_created = 0

    for email in emails:
        try:
            analysis = analyze_email(
                sender=email.sender or "",
                subject=email.subject or "",
                body=email.body or "",
                email_date=email.email_date
            )

            # Update email intelligence
            email.category = analysis["category"]
            email.priority = analysis["priority"]
            email.summary = analysis["summary"]
            email.action_items = analysis["action_items"]
            email.deadlines = analysis["deadlines"]
            email.scheduled_events = analysis["scheduled_events"]
            email.historical_dates = analysis["historical_dates"]
            email.reply_required = analysis["reply_required"]
            email.context = analysis.get("context", {})

            # Recover missing individual tasks.
            # Existing tasks and their statuses are preserved.
            created = create_tasks_from_email(db, email)

            tasks_created += created

            db.commit()
            analyzed += 1

        except Exception as error:
            db.rollback()
            failed += 1

            print(
                f"Reanalysis failed for email "
                f"{email.id}: {error}"
            )

    return {
        "total_selected": len(emails),
        "analyzed": analyzed,
        "failed": failed,
        "tasks_created": tasks_created,
        "force": force,
        "offset": offset,
"total_available": total_available,
"next_offset": offset + len(emails),
"has_more": offset + len(emails) < total_available
    }

def sync_gmail_emails(db: Session, max_results: int = 10):
    emails = fetch_recent_emails(max_results=max_results)

    return process_email_batch(db, emails)








def sync_gmail_incremental(db: Session, max_results: int = 25):
    state = get_gmail_sync_state(db)

    # RESUME EXISTING RECOVERY
    if state and state.recovery_in_progress:
        sync_type = "initial" if not state.history_id else "recovery"

    # START INITIAL SYNC
    elif not state or not state.history_id:
        print("Starting initial Gmail synchronisation...")

        starting_history_id = get_current_history_id()

        save_recovery_progress(
            db,
            page_token=None,
            recovery_history_id=starting_history_id
        )
        db.commit()

        sync_type = "initial"

    # NORMAL INCREMENTAL SYNC
    else:
        try:
            result = get_gmail_history(state.history_id)

        except HttpError as error:
            if error.resp.status != 404:
                raise

            print("Gmail history expired. Starting paginated recovery.")

            recovery_history_id = get_current_history_id()

            save_recovery_progress(
                db,
                page_token=None,
                recovery_history_id=recovery_history_id
            )
            db.commit()

            sync_type = "recovery"

        else:
            emails = result.get("emails", [])
            incremental_result = process_email_batch(db, emails)

            deleted_count = process_deleted_emails(
                db,
                result.get("messages_deleted", [])
            )

            new_history_id = (
                result.get("history_id") or state.history_id
            )

            save_gmail_sync_state(db, new_history_id)

            return {
                "sync_type": "incremental",
                **incremental_result,
                "permanently_deleted": deleted_count,
                "history_id": new_history_id
            }

    # FETCH ONE RECOVERY BATCH
    state = get_gmail_sync_state(db)

    batch = fetch_all_inbox_emails(
        max_results=max_results,
        page_token=state.recovery_page_token
    )

    emails = batch.get("emails", [])
    next_page_token = batch.get("next_page_token")

    try:
        # Process without committing yet.
        batch_result = process_email_batch(
            db,
            emails,
            commit=False
        )

        if next_page_token:
            save_recovery_progress(
                db,
                page_token=next_page_token,
                recovery_history_id=state.recovery_history_id
            )

        else:
            recovery_history_id = state.recovery_history_id

            complete_recovery(
                db,
                recovery_history_id
            )

        # Commit emails and recovery progress together.
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "sync_type": sync_type,
        **batch_result,
        "recovery_in_progress": bool(next_page_token),
        "history_id": (
            state.history_id
            if next_page_token
            else recovery_history_id
        )
    }

def backfill_existing_read_status(
    db: Session,
    offset=0,
    batch_size=25
):
    emails = (
        db.query(Email)
        .order_by(Email.email_date.desc())
        .offset(offset)
        .limit(batch_size)
        .all()
    )

    service = get_gmail_service()
    updated = 0
    skipped = 0

    try:
        for email in emails:
            try:
                details = execute_with_retry(
                    service.users().messages().get(
                        userId="me",
                        id=email.id,
                        format="minimal"
                    )
                )

                label_ids = details.get("labelIds", [])
                email.is_read = "UNREAD" not in label_ids
                updated += 1

            except HttpError as error:
                if error.resp.status == 404:
                    skipped += 1
                    continue
                raise

        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "processed": len(emails),
        "updated": updated,
        "skipped": skipped,
        "next_offset": offset + len(emails),
        "complete": len(emails) < batch_size
    }
