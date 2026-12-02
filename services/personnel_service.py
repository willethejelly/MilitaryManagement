
from data.google_sheets import sheets
from models.personnel import Personnel

from gspread.utils import rowcol_to_a1

class PersonnelService:

    def __init__(self):
        self.worksheet = sheets.get_worksheet("Main")
        self.reqs_worksheet = sheets.get_worksheet("Reqs")

    def find_personnel(self, discord_id: str):

        records = self.worksheet.get_all_records()

        for record in records:

            if str(record["Discord_ID"]) == str(discord_id):

                return Personnel(
                    discord_id=str(record["Discord_ID"]),
                    roblox_username=record["Roblox_Username"],
                    rank=record["Rank"],
                    alias=record["Alias"],
                    unit=record['Unit'],
                    ep=record['EP'],
                    tp=record['TP'],
                    pr=record['PR'],
                    last_event=record["last_event"],
                    promotion=record['Promotion'],
                    strikes=record['Strikes'],
                    loa=record['LOA'],
                    region=record["Region"],
                    medical_certification=record['Medical_Certification']
                )

        return None
    
    
    def modify_personnel(self, discord_id: str, field: str, value):
        headers = self.worksheet.row_values(1)

        if field not in headers:
            raise ValueError(f"Field '{field}' does not exist.")

        if field == "Discord_ID":
            raise ValueError("Discord ID cannot be modified.")

        discord_id_column = headers.index("Discord_ID") + 1
        field_column = headers.index(field) + 1

        discord_ids = self.worksheet.col_values(discord_id_column)

        try:
            row_number = discord_ids.index(str(discord_id)) + 1
        except ValueError:
            raise ValueError("Personnel record not found.")

        self.worksheet.update_cell(row_number, field_column, value)
    
    def add_points(self, member_id, field, amount):

        personnel = self.find_personnel(member_id)

        if personnel is None:
            raise ValueError("Personnel not found.")

        current_value = int(getattr(personnel, field.lower()))

        new_value = current_value + amount

        self.modify_personnel(
            member_id,
            field,
            new_value
        )

        return current_value, new_value
    
    def remove_points(self, member_id, field, amount):
        personnel = self.find_personnel(member_id)

        if personnel is None:
            raise ValueError("Personnel not found.")

        current_value = getattr(personnel, field.lower())

        if current_value < amount:
            raise ValueError(f"Not enough {field}.")

        new_value = current_value - amount

        self.modify_personnel(
            member_id,
            field,
            new_value
        )

        return current_value, new_value
    
    
    def convert_ep(self, discord_id: str):
        records = self.worksheet.get_all_records()
        headers = self.worksheet.row_values(1)

        # Find the user's record
        for index, record in enumerate(records):
            if str(record["Discord_ID"]) == str(discord_id):
                row_number = index + 2

                ep = int(record["EP"] or 0)
                tp = int(record["TP"] or 0)

                if ep < 4:
                    raise ValueError(
                        f"You need 4 EP to convert. You currently have {ep}."
                    )

                new_ep = ep - 4
                new_tp = tp + 1

                ep_column = headers.index("EP") + 1
                tp_column = headers.index("TP") + 1

                # Update both values in one Sheets API request
                self.worksheet.batch_update(
                    [
                        {
                            "range": rowcol_to_a1(row_number, ep_column),
                            "values": [[new_ep]]
                        },
                        {
                            "range": rowcol_to_a1(row_number, tp_column),
                            "values": [[new_tp]]
                        }
                    ],
                    value_input_option="RAW"
                )

                return new_ep, new_tp

        raise ValueError("You don't have a personnel record.")
    
    def get_promotion_options(self, current_rank):

        records = self.reqs_worksheet.get_all_records()

        for record in records:
            if str(record["Rank"]).strip().lower() == current_rank.strip().lower():

                next_rank = str(record["PROMOTES TO"]).strip()

                if next_rank:
                    return [next_rank]

        return []

    def get_promotion_rule(self, current_rank, requested_rank):

        records = self.reqs_worksheet.get_all_records()

        for record in records:
            if (
                str(record["Rank"]).strip().lower() == current_rank.strip().lower()
                and
                str(record["PROMOTES TO"]).strip().lower() == requested_rank.strip().lower()
            ):
                return record

        return None

    def check_promotion_requirements(self, personnel, rule):
    
        results = {}
    
        for field in ["EP", "TP", "PR"]:
        
            required = rule[field]
            current = getattr(personnel, field.lower())
    
            if str(required).strip().upper() == "N/A":
                results[field] = {
                    "required": "N/A",
                    "current": current,
                    "met": None
                }
    
            else:
                required = int(required)
                current = int(current or 0)
    
                results[field] = {
                    "required": required,
                    "current": current,
                    "met": current >= required
                }
    
        exam_required = str(rule["EXAM"]).strip().upper()

        results["EXAM"] = {
            "required": exam_required,
            "current": "Not verified",
            "met": False if exam_required == "YES" else None
        }
    
        return results

    
from data.google_sheets import sheets
from models.personnel import Personnel

from gspread.utils import rowcol_to_a1

class PersonnelService:

    def __init__(self):
        self.worksheet = sheets.get_worksheet("Main")
        self.reqs_worksheet = sheets.get_worksheet("Reqs")

    def find_personnel(self, discord_id: str):

        records = self.worksheet.get_all_records()

        for record in records:

            if str(record["Discord_ID"]) == str(discord_id):

                return Personnel(
                    discord_id=str(record["Discord_ID"]),
                    roblox_username=record["Roblox_Username"],
                    rank=record["Rank"],
                    alias=record["Alias"],
                    unit=record['Unit'],
                    ep=record['EP'],
                    tp=record['TP'],
                    pr=record['PR'],
                    last_event=record["last_event"],
                    promotion=record['Promotion'],
                    strikes=record['Strikes'],
                    loa=record['LOA'],
                    region=record["Region"],
                    medical_certification=record['Medical_Certification']
                )

        return None
    
    
    def modify_personnel(self, discord_id: str, field: str, value):
        headers = self.worksheet.row_values(1)

        if field not in headers:
            raise ValueError(f"Field '{field}' does not exist.")

        if field == "Discord_ID":
            raise ValueError("Discord ID cannot be modified.")

        discord_id_column = headers.index("Discord_ID") + 1
        field_column = headers.index(field) + 1

        discord_ids = self.worksheet.col_values(discord_id_column)

        try:
            row_number = discord_ids.index(str(discord_id)) + 1
        except ValueError:
            raise ValueError("Personnel record not found.")

        self.worksheet.update_cell(row_number, field_column, value)
    
    def add_points(self, member_id, field, amount):

        personnel = self.find_personnel(member_id)

        if personnel is None:
            raise ValueError("Personnel not found.")

        current_value = int(getattr(personnel, field.lower()))

        new_value = current_value + amount

        self.modify_personnel(
            member_id,
            field,
            new_value
        )

        return current_value, new_value
    
    def remove_points(self, member_id, field, amount):
        personnel = self.find_personnel(member_id)

        if personnel is None:
            raise ValueError("Personnel not found.")

        current_value = getattr(personnel, field.lower())

        if current_value < amount:
            raise ValueError(f"Not enough {field}.")

        new_value = current_value - amount

        self.modify_personnel(
            member_id,
            field,
            new_value
        )

        return current_value, new_value
    
    
    def convert_ep(self, discord_id: str):
        records = self.worksheet.get_all_records()
        headers = self.worksheet.row_values(1)

        # Find the user's record
        for index, record in enumerate(records):
            if str(record["Discord_ID"]) == str(discord_id):
                row_number = index + 2

                ep = int(record["EP"] or 0)
                tp = int(record["TP"] or 0)

                if ep < 4:
                    raise ValueError(
                        f"You need 4 EP to convert. You currently have {ep}."
                    )

                new_ep = ep - 4
                new_tp = tp + 1

                ep_column = headers.index("EP") + 1
                tp_column = headers.index("TP") + 1

                # Update both values in one Sheets API request
                self.worksheet.batch_update(
                    [
                        {
                            "range": rowcol_to_a1(row_number, ep_column),
                            "values": [[new_ep]]
                        },
                        {
                            "range": rowcol_to_a1(row_number, tp_column),
                            "values": [[new_tp]]
                        }
                    ],
                    value_input_option="RAW"
                )

                return new_ep, new_tp

        raise ValueError("You don't have a personnel record.")
    
    def add_personnel(
        self,
        discord_id,
        roblox_username,
        rank,
        alias,
        region,
        medical_certification=""
        ):
        if self.find_personnel(str(discord_id)) is not None:
            raise ValueError("This user already exists in the ORBAT.")
        self.worksheet.append_row(
            [
                str(discord_id),
                roblox_username,
                rank,
                alias,
                "",       # Unit
                0,        # EP
                0,        # TP
                0,        # PR
                "",       # last_event
                False,    # Promotion
                0,        # Strikes
                False,    # LOA
                region,
                medical_certification
            ],
            value_input_option="RAW"
        )


    def get_all_ranks(self):
        records = self.reqs_worksheet.get_all_records()

        return list(dict.fromkeys(
            str(record["Rank"]).strip()
            for record in records
            if record.get("Rank")
        ))
    
    def get_promotion_options(self, current_rank):

        records = self.reqs_worksheet.get_all_records()

        for record in records:
            if str(record["Rank"]).strip().lower() == current_rank.strip().lower():

                next_rank = str(record["PROMOTES TO"]).strip()

                if next_rank:
                    return [next_rank]

        return []

    def get_promotion_rule(self, current_rank, requested_rank):

        records = self.reqs_worksheet.get_all_records()

        for record in records:
            if (
                str(record["Rank"]).strip().lower() == current_rank.strip().lower()
                and
                str(record["PROMOTES TO"]).strip().lower() == requested_rank.strip().lower()
            ):
                return record

        return None

    def check_promotion_requirements(self, personnel, rule):
    
        results = {}
    
        for field in ["EP", "TP", "PR"]:
        
            required = rule[field]
            current = getattr(personnel, field.lower())
    
            if str(required).strip().upper() == "N/A":
                results[field] = {
                    "required": "N/A",
                    "current": current,
                    "met": None
                }
    
            else:
                required = int(required)
                current = int(current or 0)
    
                results[field] = {
                    "required": required,
                    "current": current,
                    "met": current >= required
                }
    
        exam_required = str(rule["EXAM"]).strip().upper()

        results["EXAM"] = {
            "required": exam_required,
            "current": "Not verified",
            "met": False if exam_required == "YES" else None
        }
    
        return results