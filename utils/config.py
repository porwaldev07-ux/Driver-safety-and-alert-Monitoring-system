import json
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def load_config(filepath):
    """Load configuration from a JSON file and override with environment variables."""
    try:
        with open(filepath, 'r') as f:
            config = json.load(f)
        
        # Override email settings from environment variables if present
        if 'email' in config:
            sender_email = os.getenv('SENDER_EMAIL')
            sender_password = os.getenv('SENDER_PASSWORD')
            
            if sender_email:
                config['email']['sender_email'] = sender_email
            if sender_password:
                config['email']['sender_password'] = sender_password
        
        return config
    except FileNotFoundError:
        print(f"Config file not found: {filepath}")
        return None
    except json.JSONDecodeError:
        print(f"Error decoding JSON from: {filepath}")
        return None

def load_contacts(filepath):
    """Load contacts from a JSON file and override with environment variables."""
    try:
        with open(filepath, 'r') as f:
            contacts = json.load(f)
        
        # Override emergency contact from environment variables if present
        contact_name = os.getenv('EMERGENCY_CONTACT_NAME')
        contact_email = os.getenv('EMERGENCY_CONTACT_EMAIL')
        contact_relation = os.getenv('EMERGENCY_CONTACT_RELATION')
        
        if contact_name and contact_email:
            # Override first contact or create new one
            if contacts.get('emergency_contacts'):
                contacts['emergency_contacts'][0] = {
                    'name': contact_name,
                    'email': contact_email,
                    'relation': contact_relation or 'Family'
                }
        
        # Override driver info from environment variables if present
        driver_name = os.getenv('DRIVER_NAME')
        driver_phone = os.getenv('DRIVER_PHONE')
        driver_vehicle = os.getenv('DRIVER_VEHICLE')
        
        if driver_name:
            contacts['driver_info']['name'] = driver_name
        if driver_phone:
            contacts['driver_info']['phone'] = driver_phone
        if driver_vehicle:
            contacts['driver_info']['vehicle'] = driver_vehicle
        
        return contacts
    except FileNotFoundError:
        print(f"Contacts file not found: {filepath}")
        return None
    except json.JSONDecodeError:
        print(f"Error decoding JSON from: {filepath}")
        return None

def validate_config(config):
    """Validate critical configuration fields."""
    if not config:
        return False
    # Add specific validation logic here if needed
    return True
