import sys
import time
from pathlib import Path
from datetime import datetime

from smartcard.CardMonitoring import CardMonitor, CardObserver

def get_app_directory():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent

    return Path(__file__).resolve().parent


HISTORY_FILE = get_app_directory() / "scan_history.txt"


def save_scan(reader, uid_decimal, uid_reversed_decimal):

    timestamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S")

    with HISTORY_FILE.open("a", encoding="utf-8") as file:

        file.write("=" * 60 + "\n")
        file.write(f"DATE:                  {timestamp}\n")
        file.write(f"READER:                {reader}\n")
        file.write(f"UID REVERSED DECIMAL:  {uid_reversed_decimal}\n")
        file.write(f"UID DECIMAL:           {uid_decimal}\n")
        file.write("=" * 60 + "\n\n")


class NFCObserver(CardObserver):

    def update(self, observable, actions):

        added_cards, removed_cards = actions

        for card in added_cards:

            if "Contactless" not in str(card.reader):
                continue

            print("\n" + "=" * 45)
            print("CARD DETECTED!")
            print("Reader:", card.reader)

            connection = None

            try:
                connection = card.createConnection()
                connection.connect()

                command = [0xFF, 0xCA, 0x00, 0x00, 0x00]

                data, sw1, sw2 = connection.transmit(command)

                if sw1 == 0x90 and sw2 == 0x00:

                    # Original UID
                    uid_decimal = int.from_bytes(data, "big")

                    # Reversed UID
                    reversed_bytes = bytes(data[::-1])
                    uid_reversed_decimal = int.from_bytes(
                        reversed_bytes, "big"
                    )

                    print("\nCARD INFORMATION")
                    print("-" * 45)
                    print(f"UID REVERSED DECIMAL: {uid_reversed_decimal}")
                    print(f"UID DECIMAL:          {uid_decimal}")
                    print("-" * 45)

                    save_scan(
                        card.reader,
                        uid_decimal,
                        uid_reversed_decimal
                    )

                else:
                    print(f"UID unavailable: {sw1:02X} {sw2:02X}")

            except Exception as error:
                print("Reading error:", error)

            finally:
                if connection is not None:
                    try:
                        connection.disconnect()
                    except Exception:
                        pass

            print("=" * 45)

        for card in removed_cards:

            if "Contactless" in str(card.reader):
                print("\nCARD REMOVED!")


def main():

    print("Smart RFID/NFC Reader")
    print("-" * 45)
    print(f"History file: {HISTORY_FILE}")

    monitor = CardMonitor()
    observer = NFCObserver()

    monitor.addObserver(observer)

    print("\nWaiting for NFC cards...")
    print("Press CTRL+C to exit.\n")

    try:
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nStopping NFC monitor...")

    finally:
        monitor.deleteObserver(observer)


if __name__ == "__main__":
    main()
