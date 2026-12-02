
import os
import gspread

from dotenv import load_dotenv


class GoogleSheets:

    def __init__(self):
        load_dotenv()

        self.sheet_id = os.getenv("GOOGLE_SHEET_ID")

        if not self.sheet_id:
            raise ValueError("GOOGLE_SHEET_ID is missing from .env")

        self.client = gspread.service_account(
            filename="credentials.json"
        )

        try:
            self.spreadsheet = self.client.open_by_key(
                self.sheet_id
            )
            print("Successfully connected to Google Sheets!")

        except PermissionError:
            raise PermissionError(
                "Google denied access to the spreadsheet. "
                "Check that you shared it with the service account "
                "and that the spreadsheet ID is correct."
            )

    def get_worksheet(self, name):
        return self.spreadsheet.worksheet(name)


# Create a reusable connection
sheets = GoogleSheets()
