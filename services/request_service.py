
import json
import uuid
from datetime import datetime, timezone

from data.google_sheets import sheets


class RequestService:

    def __init__(self):
        self.worksheet = sheets.get_worksheet("Requests")

    def create_request(self, request):

        request_id = uuid.uuid4().hex[:8].upper()

        row = [
            request_id,
            request["type"],
            str(request["member_id"]),
            str(request["requester_id"]),
            request.get("field", ""),
            str(request.get("value", "")),
            request.get("amount", ""),
            request.get("current_rank", ""),
            request.get("unit", ""),
            request.get("reason", "No reason provided."),
            request.get("evidence", "") or "",
            request.get("evidence_type", "") or "",
            json.dumps(request.get("requirements", {})),
            "pending",
            datetime.now(timezone.utc).isoformat(),
            "",
            ""
        ]

        self.worksheet.append_row(
            row,
            value_input_option="RAW"
        )

        return request_id

    
    def get_request(self, request_id):

        request_id = str(request_id).strip().upper()

        records = self.worksheet.get_all_values()

        if not records:
            print("REQUEST SHEET IS EMPTY")
            return None

        headers = [header.strip() for header in records[0]]

        print(f"Looking for request ID: {repr(request_id)}")
        print(f"Available headers: {headers}")

        try:
            id_column = headers.index("Request_ID")
        except ValueError:
            print("Request_ID column not found!")
            return None

        for row_number, row in enumerate(records[1:], start=2):

            if len(row) <= id_column:
                continue

            stored_id = str(row[id_column]).strip().upper()

            print(
                f"Row {row_number}: "
                f"Stored ID = {repr(stored_id)}"
            )

            if stored_id == request_id:

                record = dict(zip(headers, row))

                return {
                    "id": stored_id,
                    "type": record["Type"],
                    "member_id": str(record["Member_ID"]),
                    "requester_id": str(record["Requester_ID"]),
                    "field": record["Field"],
                    "value": record["Value"],
                    "amount": int(record["Amount"] or 0),
                    "current_rank": record["Current_Rank"],
                    "unit": record["Unit"],
                    "reason": record["Reason"],
                    "evidence": record["Evidence_URL"] or None,
                    "evidence_type": record["Evidence_Type"] or None,
                    "requirements": json.loads(
                        record["Requirements_JSON"] or "{}"
                    ),
                    "status": record["Status"],
                    "created_at": record["Created_At"],
                    "reviewed_by": record["Reviewed_By"],
                    "reviewed_at": record["Reviewed_At"]
                }

        print(f"NO MATCH FOUND FOR: {repr(request_id)}")
        return None


    def update_status(self, request_id, status, reviewed_by=None):

        records = self.worksheet.get_all_values()

        headers = records[0]

        id_column = headers.index("Request_ID")
        status_column = headers.index("Status")

        for row_number, row in enumerate(records[1:], start=2):

            if row[id_column] == str(request_id):

                if row[status_column] != "pending":
                    raise ValueError(
                        "This request has already been processed."
                    )

                self.worksheet.update_cell(
                    row_number,
                    status_column + 1,
                    status
                )

                if reviewed_by is not None:

                    reviewed_column = headers.index("Reviewed_By")
                    reviewed_at_column = headers.index("Reviewed_At")

                    self.worksheet.update(
                        [[
                            str(reviewed_by),
                            datetime.now(timezone.utc).isoformat()
                        ]],
                        f"{chr(65 + reviewed_column)}{row_number}:"
                        f"{chr(65 + reviewed_at_column)}{row_number}"
                    )

                return True

        raise ValueError("Request not found.")
    
    def save_message_id(self, request_id, message_id):

        records = self.worksheet.get_all_values()
        headers = records[0]

        id_column = headers.index("Request_ID")
        message_column = headers.index("Message_ID")

        for row_number, row in enumerate(records[1:], start=2):

            if row[id_column] == str(request_id):

                self.worksheet.update_cell(
                    row_number,
                    message_column + 1,
                    str(message_id)
                )
                return

        raise ValueError("Request not found.")

    def get_pending_requests(self):

        records = self.worksheet.get_all_records()

        return [
            {
                "id": str(record["Request_ID"]),
                "message_id": str(record["Message_ID"])
            }
            for record in records
            if record["Status"] == "pending"
            and record["Message_ID"]
        ]
