# DISCLAIMER: This is just what i did to get it to work, there may be other ways to do it.

# SECOND DISCLAIMER: Currently the bot is set up for a testing enviorment and needs some changes before it can be used outside testing.

# Using a Google Cloud Service Account with Google Sheets API to interact with google sheets

1. Open the Google Cloud Console. https://console.cloud.google.com/

2. Sign in with your Google account.

3. Open the project selector.

4. Click New Project.

5. Name it something idk like "Military Management"

6. Click Create

7. Enable google sheets API for the project https://console.developers.google.com/apis/api/sheets.googleapis.com/overview?project=195667836783 

8. Open Service Accounts https://console.cloud.google.com/iam-admin/serviceaccounts

9. Select your project.

10. Click Create Service Account.

11. Name it something idk like military-management-bot

12. Create and Continue

# Intergrating it with the discord bot

1. Open the service account you just created.

2. Go to the Keys tab.

3. Click Add Key > Create new key.

4. Choose JSON.

5. Put the downloaded file in the root folder of the discord bot and rename it to "credentials.json"

This is so the python bot can edit the google sheet with the service account you created.

# Creating the .env file

1. Create a file called ".env" inside the discord bots root folder

2. Fill its contents with:
DISCORD_TOKEN=YOUR_BOT_TOKEN
TEST_GUILD_ID=TESTING_SERVER_ID
GOOGLE_SHEET_ID=SHEET_ID
DATA_MANAGER_ROLE_ID=SELF_EXPLANTORY