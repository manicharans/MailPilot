
from app.database import SessionLocal
from app.services.email_sync import backfill_existing_read_status

def main():
    db = SessionLocal()
    offset = 0
    total_updated = 0
    total_skipped = 0

    try:
        while True:
            result = backfill_existing_read_status(
                db=db,
                offset=offset,
                batch_size=25
            )

            total_updated += result["updated"]
            total_skipped += result["skipped"]

            print(
                f"Processed: {result['processed']} | "
                f"Updated: {result['updated']} | "
                f"Skipped: {result['skipped']}"
            )

            if result["complete"]:
                break

            offset = result["next_offset"]

        print("\nBackfill completed!")
        print(f"Total updated: {total_updated}")
        print(f"Total skipped: {total_skipped}")

    except Exception as error:
        print(f"Backfill failed: {error}")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
