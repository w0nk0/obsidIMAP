#!/usr/bin/env python3
"""
obsidIMAP Configuration Setup Wizard

Interactive setup script for creating Email_import_config.md files.
Run this once to configure your email import settings.
"""

import argparse
import getpass
import re
from pathlib import Path
import sys

# Email provider presets
EMAIL_PROVIDERS = {
    "1": {
        "name": "Gmail",
        "imap_server": "imap.gmail.com",
        "imap_port": 993,
        "help": "Requires App Password: https://support.google.com/accounts/answer/185833"
    },
    "2": {
        "name": "Outlook/Office365",
        "imap_server": "outlook.office365.com",
        "imap_port": 993,
        "help": "May require App Password: https://support.microsoft.com/en-us/account-billing"
    },
    "3": {
        "name": "Yahoo Mail",
        "imap_server": "imap.mail.yahoo.com",
        "imap_port": 993,
        "help": "Requires App Password: https://help.yahoo.com/kb/SLN4025.html"
    },
    "4": {
        "name": "Custom/Other",
        "imap_server": None,
        "imap_port": 993,
        "help": "Check your email provider's IMAP settings"
    }
}


def select_email_provider() -> dict:
    """Interactive provider selection with helpful hints."""
    print("\n" + "=" * 60)
    print("STEP 1: Select your email provider")
    print("=" * 60)

    for key, provider in EMAIL_PROVIDERS.items():
        print(f"{key}. {provider['name']}")

    while True:
        choice = input("\nSelect provider (1-4): ").strip()
        if choice in EMAIL_PROVIDERS:
            provider = EMAIL_PROVIDERS[choice]

            # Display help
            if provider['help']:
                print(f"\n💡 {provider['help']}")
                input("\nPress Enter when you have your credentials ready...")

            return provider
        print("Invalid choice, please try again.")


def collect_email() -> str:
    """Collect and validate email address."""
    print("\n" + "=" * 60)
    print("STEP 2: Enter your email address")
    print("=" * 60)

    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    while True:
        email = input("\nEmail address: ").strip()
        if re.match(email_pattern, email):
            return email
        print("❌ Invalid email format. Please try again.")


def collect_password() -> str:
    """Collect password securely using getpass."""
    print("\n" + "=" * 60)
    print("STEP 3: Enter your password")
    print("=" * 60)
    print("\n💡 For Gmail, Yahoo, and Outlook, use an App Password!")
    print("   Do not use your regular account password.\n")

    while True:
        password = getpass.getpass("Password (will not be displayed): ")
        password_confirm = getpass.getpass("Confirm password: ")

        if password == password_confirm:
            if password:
                return password
            print("❌ Password cannot be empty.")
        else:
            print("❌ Passwords do not match. Please try again.")


def collect_keywords() -> list:
    """Collect at least one keyword with add-more loop."""
    print("\n" + "=" * 60)
    print("STEP 4: Email Filtering Keywords")
    print("=" * 60)
    print("\nEnter keywords to match in email Subject or Body.")
    print("Emails matching ANY keyword will be imported.\n")

    keywords = []
    while True:
        keyword = input(f"Keyword {len(keywords) + 1} (required): ").strip()
        if keyword:
            keywords.append(keyword)

            if len(keywords) >= 1:
                more = input(f"  Add another keyword? (y/n): ").strip().lower()
                if more not in ['y', 'yes']:
                    break
        else:
            print("❌ Keyword cannot be empty.")

    return keywords


def collect_imap_server() -> tuple:
    """Collect IMAP server and port for custom providers."""
    print("\n" + "=" * 60)
    print("IMAP Server Settings")
    print("=" * 60)

    server = input("IMAP server (e.g., imap.example.com): ").strip()
    while not server:
        print("❌ Server cannot be empty")
        server = input("IMAP server: ").strip()

    port_input = input("IMAP port [default: 993]: ").strip()
    port = int(port_input) if port_input else 993

    return server, port


def collect_folder_paths() -> dict:
    """Collect import and processed folder paths."""
    print("\n" + "=" * 60)
    print("STEP 5: Folder Configuration")
    print("=" * 60)

    import_folder = input("Import folder in vault (e.g., Inbox/Emails): ").strip()
    while not import_folder:
        print("❌ Import folder cannot be empty")
        import_folder = input("Import folder in vault: ").strip()

    processed_folder = input("Processed folder on server (e.g., INBOX/Obsidian_Imported): ").strip()
    while not processed_folder:
        print("❌ Processed folder cannot be empty")
        processed_folder = input("Processed folder on server: ").strip()

    return {
        'import_folder': import_folder,
        'processed_folder': processed_folder
    }


def write_config_file(config: dict, output_path: Path, dry_run: bool = False):
    """Write configuration to YAML frontmatter format."""

    # Build list items
    target_folders_yaml = "\n".join(f"  - \"{f}\"" for f in config['target_folders'])
    keywords_yaml = "\n".join(f"  - \"{kw}\"" for kw in config['keywords'])
    blacklist_yaml = "\n".join(f"  - \"{item}\"" for item in config['blacklist'])

    yaml_content = f"""---
email_user: \"{config['email_user']}\"
email_password: \"{config['email_password']}\"
imap_server: \"{config['imap_server']}\"
imap_port: {config['imap_port']}
target_folders:
{target_folders_yaml}
keywords:
{keywords_yaml}
blacklist:
{blacklist_yaml}
import_folder: \"{config['import_folder']}\"
daily_note_folder: \"{config['daily_note_folder']}\"
processed_folder: \"{config['processed_folder']}\"
dry_run: {str(config['dry_run']).lower()}
---
# Email Import Configuration

This file controls the obsidIMAP email importer script.

## Quick Start
1. Review settings above (in YAML frontmatter between --- markers)
2. Set `dry_run: true` to test without making changes
3. Run: `uv run imap_to_obsidian.py`
4. When satisfied, set `dry_run: false` for real imports

## Settings Explanation
- **email_user** & **email_password**: Your IMAP credentials
  - Gmail: Use App Password (not regular password)
  - Outlook/Office365: May require App Password
  - Yahoo: Requires App Password

- **target_folders**: Which IMAP folders to search
  - Examples: INBOX, Archive, Work/Projects

- **keywords**: Emails matching ANY keyword are imported
  - Matched in Subject OR Body
  - Case-insensitive
  - Examples: Rechnung, invoice, receipt, project

- **blacklist**: Emails containing these are NEVER imported
  - Use for: newsletter, unsubscribe, spam, promotional
  - Applied even if email matches keywords

- **import_folder**: Where in vault to save markdown files
  - Example: Inbox/Emails, Work/Emails

- **processed_folder**: Server folder to move emails after import
  - Prevents re-importing same emails
  - Example: INBOX/Obsidian_Imported, [Gmail]/All Mail/Obsidian

- **dry_run**: Safety mode
  - `true`: Preview what would happen (no files created, no emails moved)
  - `false`: Actually create files and move emails

## Tips
- Always test with dry_run: true first!
- Check processed_folder exists on your email server
- Keywords are case-insensitive
- Use specific keywords to avoid importing too many emails
- Blacklist helps filter out newsletters/spam

## Python Script
- [[IMAP importer script]]
"""

    if dry_run:
        print("\n" + "=" * 60)
        print("DRY RUN - Config that would be written:")
        print("=" * 60)
        print(yaml_content)
        print("=" * 60)
        print(f"\nWould write to: {output_path}")
    else:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(yaml_content)
        print(f"\n✅ Configuration file created: {output_path}")
        print(f"\nNext steps:")
        print(f"  1. Review the config file if needed")
        print(f"  2. Run: uv run imap_to_obsidian.py")
        print(f"  3. Check your imported emails in: {config['import_folder']}")


def main():
    """Main wizard entry point."""
    parser = argparse.ArgumentParser(description="obsidIMAP Configuration Setup Wizard")
    parser.add_argument("--config", "-c", help="Output config file path")
    parser.add_argument("--dry-run", action="store_true", help="Show config without writing file")
    args = parser.parse_args()

    # Determine output path
    if args.config:
        output_path = Path(args.config)
    else:
        output_path = Path("/home/nico/ObsidiMax/Email_import_config.md")

    print("\n" + "=" * 60)
    print("obsidIMAP Configuration Setup Wizard")
    print("=" * 60)
    print(f"\nThis will create: {output_path}\n")

    try:
        # Step 1: Provider selection
        provider = select_email_provider()

        # Step 2: Email address
        email = collect_email()

        # Step 3: Password
        password = collect_password()

        # Step 4: Keywords
        keywords = collect_keywords()

        # Step 5: IMAP server (if custom)
        if provider['imap_server'] is None:
            server, port = collect_imap_server()
        else:
            server = provider['imap_server']
            port = provider['imap_port']

        # Step 6: Folders
        folders = collect_folder_paths()

        # Build config
        config = {
            'email_user': email,
            'email_password': password,
            'imap_server': server,
            'imap_port': port,
            'target_folders': ['INBOX'],
            'keywords': keywords,
            'blacklist': ['newsletter', 'unsubscribe', 'spam'],
            'import_folder': folders['import_folder'],
            'daily_note_folder': '_daily',
            'processed_folder': folders['processed_folder'],
            'dry_run': True,
        }

        # Write config
        write_config_file(config, output_path, args.dry_run)

        if not args.dry_run:
            print("\n" + "=" * 60)
            print("Setup Complete!")
            print("=" * 60)
            print(f"\nYour config has been saved to: {output_path}")
            print("\nNext steps:")
            print("  1. Review the config file if you want to make changes")
            print("  2. Run: uv run imap_to_obsidian.py")
            print(f"  3. Your emails will be imported to: {folders['import_folder']}")
            print(f"\n💡 Tip: Set dry_run: false in the config when you're ready!")

    except KeyboardInterrupt:
        print("\n\n✗ Setup cancelled by user.")
        sys.exit(0)


if __name__ == "__main__":
    main()
