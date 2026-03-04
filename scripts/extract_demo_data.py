#!/usr/bin/env python3
"""
Demo Call Data Extraction Script
Extracts structured account information from demo call transcripts
"""

import json
import re
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path


class DemoDataExtractor:
    def __init__(self):
        self.service_keywords = {
            'fire_protection': ['fire protection', 'fire safety', 'fire systems'],
            'sprinkler_systems': ['sprinkler', 'sprinkler system', 'fire sprinkler'],
            'fire_alarms': ['fire alarm', 'alarm system', 'fire detection'],
            'extinguishers': ['extinguisher', 'fire extinguisher'],
            'emergency_lighting': ['emergency lights', 'emergency lighting'],
            'hvac': ['hvac', 'heating', 'ventilation', 'air conditioning'],
            'electrical': ['electrical', 'electrician', 'electrical work'],
            'facility_maintenance': ['maintenance', 'facility', 'building maintenance']
        }
        
        self.emergency_keywords = [
            'sprinkler leak', 'leaking sprinkler', 'water damage',
            'fire alarm', 'alarm going off', 'emergency',
            'no water pressure', 'system failure', 'broken sprinkler',
            'fire', 'smoke', 'burning smell'
        ]
        
        self.business_hours_patterns = [
            r'(\d{1,2}:\d{2}\s*(?:am|pm))\s*(?:to|-|until)\s*(\d{1,2}:\d{2}\s*(?:am|pm))',
            r'(\d{1,2}\s*(?:am|pm))\s*(?:to|-|until)\s*(\d{1,2}\s*(?:am|pm))',
            r'(\d{1,2}:\d{2})\s*(?:to|-|until)\s*((\d{1,2}:\d{2})'
        ]
        
        self.day_patterns = {
            'monday': 'Mon', 'tuesday': 'Tue', 'wednesday': 'Wed',
            'thursday': 'Thu', 'friday': 'Fri', 'saturday': 'Sat', 'sunday': 'Sun',
            'mon': 'Mon', 'tue': 'Tue', 'wed': 'Wed', 'thu': 'Thu', 'fri': 'Fri',
            'sat': 'Sat', 'sun': 'Sun'
        }

    def extract_company_name(self, transcript: str) -> Optional[str]:
        """Extract company name from transcript"""
        # Look for patterns like "We are [Company Name]" or "This is [Company Name]"
        patterns = [
            r'(?:we are|this is|i\'m calling from|i work for)\s+([A-Z][a-zA-Z\s&]+?)(?:\.|,|\s|$)',
            r'(?:my company is|our company is)\s+([A-Z][a-zA-Z\s&]+?)(?:\.|,|\s|$)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, transcript, re.IGNORECASE)
            if matches:
                company = matches[0].strip()
                if len(company) > 2 and len(company) < 50:
                    return company.title()
        
        return None

    def extract_services(self, transcript: str) -> List[str]:
        """Extract services mentioned in transcript"""
        transcript_lower = transcript.lower()
        services_found = set()
        
        for service, keywords in self.service_keywords.items():
            for keyword in keywords:
                if keyword in transcript_lower:
                    services_found.add(service)
                    break
        
        return list(services_found)

    def extract_business_hours(self, transcript: str) -> Dict[str, Any]:
        """Extract business hours from transcript"""
        business_hours = {
            'days': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],  # Default assumption
            'start': None,
            'end': None,
            'timezone': None
        }
        
        # Extract days
        days_found = set()
        for full_day, short_day in self.day_patterns.items():
            if full_day.lower() in transcript.lower():
                days_found.add(short_day)
        
        if days_found:
            business_hours['days'] = sorted(list(days_found))
        
        # Extract hours
        for pattern in self.business_hours_patterns:
            matches = re.findall(pattern, transcript, re.IGNORECASE)
            if matches:
                start_time, end_time = matches[0]
                business_hours['start'] = self._normalize_time(start_time)
                business_hours['end'] = self._normalize_time(end_time)
                break
        
        # Extract timezone
        timezone_patterns = [
            r'(eastern|ET|EST|EDT)',
            r'(central|CT|CST|CDT)',
            r'(mountain|MT|MST|MDT)',
            r'(pacific|PT|PST|PDT)'
        ]
        
        for pattern in timezone_patterns:
            if re.search(pattern, transcript, re.IGNORECASE):
                tz = re.search(pattern, transcript, re.IGNORECASE).group(1).lower()
                business_hours['timezone'] = self._map_timezone(tz)
                break
        
        return business_hours

    def extract_emergency_definition(self, transcript: str) -> List[str]:
        """Extract emergency triggers from transcript"""
        transcript_lower = transcript.lower()
        emergencies_found = set()
        
        for keyword in self.emergency_keywords:
            if keyword in transcript_lower:
                emergencies_found.add(keyword)
        
        return list(emergencies_found)

    def extract_phone_numbers(self, transcript: str) -> List[str]:
        """Extract phone numbers from transcript"""
        patterns = [
            r'\(\d{3}\)\s*\d{3}[-.\s]?\d{4}',
            r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}',
            r'\d{10}'
        ]
        
        phones = []
        for pattern in patterns:
            matches = re.findall(pattern, transcript)
            phones.extend(matches)
        
        return list(set(phones))

    def extract_address(self, transcript: str) -> Optional[str]:
        """Extract address from transcript"""
        # Simple pattern for addresses
        pattern = r'\d+\s+([A-Z][a-zA-Z\s]+?),\s*([A-Z]{2})\s*\d{5}'
        matches = re.findall(pattern, transcript)
        
        if matches:
            street, state_zip = matches[0]
            return f"{street.strip()}, {state_zip.strip()}"
        
        return None

    def _normalize_time(self, time_str: str) -> str:
        """Normalize time string to 24-hour format"""
        time_str = time_str.strip().lower()
        
        # Remove spaces and convert to 24-hour
        if 'am' in time_str or 'pm' in time_str:
            time_part = time_str.replace('am', '').replace('pm', '').strip()
            
            if 'pm' in time_str and not time_part.startswith('12'):
                hour_min = time_part.split(':')
                if len(hour_min) == 2:
                    hour = int(hour_min[0])
                    minute = hour_min[1]
                    hour += 12
                    time_part = f"{hour:02d}:{minute}"
                else:
                    hour = int(time_part)
                    hour += 12
                    time_part = f"{hour:02d}:00"
            else:
                if ':' not in time_part:
                    time_part = f"{time_part}:00"
                else:
                    hour_min = time_part.split(':')
                    if len(hour_min) == 2:
                        time_part = f"{int(hour_min[0]):02d}:{hour_min[1]}"
            
            return time_part
        
        # If already in 24-hour format
        if ':' in time_str:
            hour_min = time_str.split(':')
            if len(hour_min) == 2:
                return f"{int(hour_min[0]):02d}:{hour_min[1]}"
        
        return time_str

    def _map_timezone(self, tz: str) -> str:
        """Map timezone abbreviations to IANA format"""
        mapping = {
            'eastern': 'America/New_York',
            'et': 'America/New_York',
            'est': 'America/New_York',
            'edt': 'America/New_York',
            'central': 'America/Chicago',
            'ct': 'America/Chicago',
            'cst': 'America/Chicago',
            'cdt': 'America/Chicago',
            'mountain': 'America/Denver',
            'mt': 'America/Denver',
            'mst': 'America/Denver',
            'mdt': 'America/Denver',
            'pacific': 'America/Los_Angeles',
            'pt': 'America/Los_Angeles',
            'pst': 'America/Los_Angeles',
            'pdt': 'America/Los_Angeles'
        }
        return mapping.get(tz, 'America/New_York')

    def generate_questions(self, extracted_data: Dict[str, Any]) -> List[str]:
        """Generate questions for missing or unclear information"""
        questions = []
        
        if not extracted_data.get('business_hours', {}).get('start'):
            questions.append("What are the specific business hours?")
        
        if not extracted_data.get('business_hours', {}).get('timezone'):
            questions.append("What timezone should we use for scheduling?")
        
        if not extracted_data.get('services_supported'):
            questions.append("What specific services does the company provide?")
        
        if not extracted_data.get('emergency_definition'):
            questions.append("What constitutes an emergency that requires immediate attention?")
        
        if not extracted_data.get('emergency_routing_rules', {}).get('primary_contact'):
            questions.append("Who should be contacted for emergency calls?")
        
        # Filter out any None values that might have slipped through
        questions = [q for q in questions if q is not None and q.strip()]
        
        return questions

    def extract_from_transcript(self, transcript: str, account_id: Optional[str] = None) -> Dict[str, Any]:
        """Main extraction function"""
        if not account_id:
            account_id = str(uuid.uuid4())[:8]
        
        # Extract all information
        company_name = self.extract_company_name(transcript)
        services = self.extract_services(transcript)
        business_hours = self.extract_business_hours(transcript)
        emergencies = self.extract_emergency_definition(transcript)
        phones = self.extract_phone_numbers(transcript)
        address = self.extract_address(transcript)
        
        # Generate questions for missing information
        questions = self.generate_questions({
            'business_hours': business_hours,
            'services_supported': services,
            'emergency_definition': emergencies
        })
        
        # Build the account memo
        account_memo = {
            'account_id': account_id,
            'company_name': company_name or f"Company_{account_id}",
            'business_hours': business_hours,
            'office_address': address,
            'services_supported': services or [],
            'emergency_definition': emergencies or [],
            'emergency_routing_rules': {
                'primary_contact': phones[0] if phones else None,
                'transfer_timeout_seconds': 60,
                'max_retries': 2
            } if phones else {},
            'non_emergency_routing_rules': {
                'voicemail': True,
                'callback_window': '24_hours',
                'collect_details': True
            },
            'call_transfer_rules': {
                'timeout_seconds': 60,
                'retry_logic': 'immediate',
                'failure_message': 'I apologize, but I\'m unable to connect you right now. Someone will call you back shortly.'
            },
            'integration_constraints': [],
            'after_hours_flow_summary': 'Collect emergency information and attempt transfer to on-call contact',
            'office_hours_flow_summary': 'Collect caller information and transfer to appropriate department',
            'questions_or_unknowns': questions or [],
            'notes': 'Generated from demo call transcript',
            'version': 'v1',
            'created_at': datetime.now().isoformat(),
            'source': 'demo'
        }
        
        return account_memo


def main():
    """Main function for testing"""
    extractor = DemoDataExtractor()
    
    # Sample transcript for testing
    sample_transcript = """
    Hi, this is John from Fire Safety Solutions. We provide fire protection services 
    including sprinkler systems and fire alarms. Our business hours are Monday through 
    Friday, 8 AM to 5 PM Eastern time. We handle emergency calls like sprinkler leaks 
    and fire alarm activations. You can reach us at (555) 123-4567. Our office is located 
    at 123 Main Street, NY 10001.
    """
    
    result = extractor.extract_from_transcript(sample_transcript)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
