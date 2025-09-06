import requests
import json
import time
import random
from datetime import datetime
import logging

class SignNowAutoInvite:
    def __init__(self, config_file="config.json"):
        """Initialize the SignNow automation system"""
        self.load_config(config_file)
        self.setup_logging()
        self.session = requests.Session()
        self.setup_headers()
    
    def load_config(self, config_file):
        """Load configuration from JSON file"""
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            
            # Required configuration
            self.group_id = config['group_id']
            self.document_id = config['document_id']
            self.brand_id = config['brand_id']
            self.txt_file = config.get('txt_file', 'recipients.txt')
            
            # Authentication (these need to be updated regularly)
            self.csrf_token = config['csrf_token']
            self.bearer_token = config['bearer_token']
            self.cookies = config['cookies']
            
            # Email settings
            self.email_settings = config.get('email_settings', {
                'subject': 'Document Signing Request',
                'message': 'Please review and sign the document.',
                'expiration_days': 30,
                'sender_email': 'your-email@example.com'
            })
            
            # Rate limiting
            self.delay_range = config.get('delay_range', [2, 5])  # seconds between requests
            self.batch_size = config.get('batch_size', 10)  # emails per batch
            self.batch_delay = config.get('batch_delay', 60)  # seconds between batches
            
        except FileNotFoundError:
            self.create_default_config(config_file)
            raise Exception(f"Created default {config_file}. Please fill in your credentials.")
    
    def create_default_config(self, config_file):
        """Create a default configuration file"""
        default_config = {
            "group_id": "YOUR_GROUP_ID",
            "document_id": "YOUR_DOCUMENT_ID", 
            "txt_file": "recipients.txt",
            "csrf_token": "YOUR_CSRF_TOKEN",
            "bearer_token": "YOUR_BEARER_TOKEN",
            "cookies": {},
            "email_settings": {
                "subject": "Document Signing Request",
                "message": "Please review and sign the document.",
                "expiration_days": 30,
                "sender_email": "error505ok@gmail.com"
            },
            "delay_range": [2, 5],
            "batch_size": 10,
            "batch_delay": 60
        }
        
        with open(config_file, 'w') as f:
            json.dump(default_config, f, indent=2)
    
    def setup_logging(self):
        """Setup logging for tracking operations"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('signnow_automation.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_headers(self):
        """Setup HTTP headers for requests"""
        self.headers = {
            "accept": "*/*",
            "accept-encoding": "gzip, deflate, br, zstd",
            "accept-language": "en-GB,en-US;q=0.9,en;q=0.8",
            "authorization": f"Bearer {self.bearer_token}",
            "content-type": "application/json",
            "origin": "https://app.signnow.com",
            "referer": f"https://app.signnow.com/api/documentgroup/{self.group_id}/groupinvite",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36",
            "x-csrf-token": self.csrf_token
        }
    
    def load_recipients(self):
        """Load email addresses from text file"""
        try:
            with open(self.txt_file, 'r') as f:
                recipients = [line.strip() for line in f if line.strip() and '@' in line]
            
            self.logger.info(f"Loaded {len(recipients)} valid email addresses")
            return recipients
        except FileNotFoundError:
            self.logger.error(f"Recipients file '{self.txt_file}' not found")
            return []
    
    def create_invite_payload(self, email):
        """Create the invitation payload for a specific email"""
        return {
            "invite_steps": [
                {
                    "order": 1,
                    "invite_emails": [
                        {
                            "email": email,
                            "subject": self.email_settings['subject'],
                            "message": self.email_settings['message'],
                            "expiration_days": self.email_settings['expiration_days'],
                            "reminder": {
                                "remind_after": 0,
                                "remind_before": 0,
                                "remind_repeat": 0
                            }
                        }
                    ],
                    "invite_actions": [
                        {
                            "role_name": "Recipient 1",
                            "email": email,
                            "action": "sign",
                            "document_id": self.document_id,
                            "allow_reassign": False,
                            "decline_by_signature": False,
                            "authentication": {
                                "type": None
                            }
                        }
                    ],
                    "invite_sms": []
                }
            ],
            "completion_emails": [
                {"email": self.email_settings['sender_email']}
            ],
            "on_complete": "document_and_attachments",
            "cc": [],
            "sign_as_merged": True,
            "brand_id": self.brand_id,
            "client_timestamp": int(time.time())
        }
    
    def send_invite(self, email):
        """Send invitation to a single email address"""
        url = f"https://app.signnow.com/api/documentgroup/{self.group_id}/groupinvite"
        payload = self.create_invite_payload(email)
        
        try:
            response = self.session.post(
                url, 
                headers=self.headers, 
                cookies=self.cookies, 
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                self.logger.info(f"✅ Successfully sent invite to {email}")
                return True, "Success"
            else:
                error_msg = f"HTTP {response.status_code}: {response.text[:200]}"
                self.logger.error(f"❌ Failed to send invite to {email} - {error_msg}")
                return False, error_msg
                
        except requests.exceptions.RequestException as e:
            error_msg = f"Request failed: {str(e)}"
            self.logger.error(f"❌ Network error for {email} - {error_msg}")
            return False, error_msg
    
    def run_automation(self, dry_run=False):
        """Run the complete automation process"""
        recipients = self.load_recipients()
        
        if not recipients:
            self.logger.error("No recipients found. Exiting.")
            return
        
        if dry_run:
            self.logger.info(f"DRY RUN: Would send invites to {len(recipients)} recipients")
            for email in recipients:
                print(f"  - {email}")
            return
        
        self.logger.info(f"Starting automation for {len(recipients)} recipients")
        
        successful = 0
        failed = 0
        
        for i, email in enumerate(recipients, 1):
            self.logger.info(f"Processing {i}/{len(recipients)}: {email}")
            
            success, message = self.send_invite(email)
            
            if success:
                successful += 1
            else:
                failed += 1
            
            # Rate limiting - random delay between requests
            if i < len(recipients):  # Don't delay after last request
                delay = random.uniform(self.delay_range[0], self.delay_range[1])
                self.logger.info(f"Waiting {delay:.1f} seconds...")
                time.sleep(delay)
            
            # Batch processing - longer delay after each batch
            if i % self.batch_size == 0 and i < len(recipients):
                self.logger.info(f"Completed batch. Waiting {self.batch_delay} seconds...")
                time.sleep(self.batch_delay)
        
        # Final summary
        self.logger.info(f"Automation completed!")
        self.logger.info(f"✅ Successful: {successful}")
        self.logger.info(f"❌ Failed: {failed}")
        self.logger.info(f"📊 Success rate: {(successful/len(recipients)*100):.1f}%")

def main():
    """Main function to run the automation"""
    print("SignNow Auto-Invite System")
    print("=" * 30)
    
    try:
        # Initialize the system
        system = SignNowAutoInvite()
        
        # Ask user for confirmation
        recipients = system.load_recipients()
        print(f"\nFound {len(recipients)} recipients in {system.txt_file}")
        print("First few emails:", recipients[:3])
        
        choice = input("\nChoose an option:\n1. Dry run (preview only)\n2. Send real invites\n3. Exit\nEnter choice (1-3): ")
        
        if choice == "1":
            system.run_automation(dry_run=True)
        elif choice == "2":
            confirm = input(f"Are you sure you want to send {len(recipients)} invites? (yes/no): ")
            if confirm.lower() == 'yes':
                system.run_automation(dry_run=False)
            else:
                print("Cancelled.")
        else:
            print("Exited.")
            
    except Exception as e:
        print(f"Error: {e}")
        print("Please check your configuration and try again.")

if __name__ == "__main__":
    main()