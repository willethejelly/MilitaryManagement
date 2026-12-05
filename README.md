1. Open the Google Cloud Console. https://console.cloud.google.com/

2. Sign in with your Google account.

3. Open the project selector.

4. Click New Project.

5. Name it something idk like "Military Management"

6. Create


Next steps

1. Enable google sheets API for the project https://console.developers.google.com/apis/api/sheets.googleapis.com/overview?project=195667836783 

Next steps

1. Open Service Accounts https://console.cloud.google.com/iam-admin/serviceaccounts

2. Select your project.

3. Click Create Service Account.

4. Name it something idk like military-management-bot

5. Create and Continue

Next steps

1. Open the service account you just created.



2. Go to the Keys tab.



3. Click Add Key > Create new key.



4. Choose JSON.

5. Put the downloaded file in the root folder and rename it to "credentials.json"

Next steps

Lastly you need to fill the fields in the .env file
DISCORD_TOKEN=
TEST_GUILD_ID=
GOOGLE_SHEET_ID=
DATA_MANAGER_ROLE_ID=