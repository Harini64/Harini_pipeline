#!/usr/bin/env python3
"""
Onboarding Update Pipeline
Updates v1 account configurations with onboarding call/form data to create v2
"""

import json
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import copy


class OnboardingUpdater:
    def __init__(self):
        self.priority_fields = [
            'business_hours',
            'emergency_definition',
            'emergency_routing_rules',
            'non_emergency_routing_rules',
            'call_transfer_rules',
            'integration_constraints'
        ]

    def load_v1_configuration(self, account_id: str, outputs_dir: str) -> Optional[Dict[str, Any]]:
        """Load existing v1 configuration"""
        v1_path = Path(outputs_dir) / account_id / "v1"
        
        # Try to load account memo
        memo_file = v1_path / "account_memo.json"
        if not memo_file.exists():
            return None
        
        with open(memo_file, 'r') as f:
            account_memo = json.load(f)
        
        # Try to load agent spec
        agent_file = v1_path / "agent_spec.json"
        agent_spec = None
        if agent_file.exists():
            with open(agent_file, 'r') as f:
                agent_spec = json.load(f)
        
        return {
            'account_memo': account_memo,
            'agent_spec': agent_spec
        }

    def extract_onboarding_updates(self, transcript: str) -> Dict[str, Any]:
        """Extract updates from onboarding transcript"""
        updates = {}
        
        # Debug: Check for Unicode in transcript
        for i, char in enumerate(transcript):
            if ord(char) > 127:
                print(f"Unicode char in transcript at position {i}: '{char}' (U+{ord(char):04X})")
        
        # Business hours extraction
        business_hours = self._extract_business_hours(transcript)
        if business_hours:
            updates['business_hours'] = business_hours
        
        # Emergency definition
        emergency_def = self._extract_emergency_definition(transcript)
        if emergency_def:
            updates['emergency_definition'] = emergency_def
        
        # Routing rules
        emergency_routing = self._extract_emergency_routing(transcript)
        if emergency_routing:
            updates['emergency_routing_rules'] = emergency_routing
        
        non_emergency_routing = self._extract_non_emergency_routing(transcript)
        if non_emergency_routing:
            updates['non_emergency_routing_rules'] = non_emergency_routing
        
        # Transfer rules
        transfer_rules = self._extract_transfer_rules(transcript)
        if transfer_rules:
            updates['call_transfer_rules'] = transfer_rules
        
        # Integration constraints
        constraints = self._extract_integration_constraints(transcript)
        if constraints:
            updates['integration_constraints'] = constraints
        
        # Office address
        address = self._extract_address(transcript)
        if address:
            updates['office_address'] = address
        
        # Debug: Check for Unicode in updates
        print(f"Extracted updates: {list(updates.keys())}")
        for key, value in updates.items():
            if isinstance(value, str):
                for i, char in enumerate(value):
                    if ord(char) > 127:
                        print(f"Unicode char in updates[{key}] at position {i}: '{char}' (U+{ord(char):04X})")
            elif isinstance(value, list):
                for i, item in enumerate(value):
                    if isinstance(item, str):
                        for j, char in enumerate(item):
                            if ord(char) > 127:
                                print(f"Unicode char in updates[{key}][{i}] at position {j}: '{char}' (U+{ord(char):04X})")
        
        return updates

    def _extract_business_hours(self, transcript: str) -> Optional[Dict[str, Any]]:
        """Extract business hours from onboarding transcript"""
        import re
        
        # Look for explicit business hour statements
        patterns = [
            r'business hours?\s+(?:are|is)\s+([^,.]+?)(?:\.|,|$)',
            r'we\'?re?\s+open\s+([^,.]+?)(?:\.|,|$)',
            r'our\s+hours?\s+(?:are|is)\s+([^,.]+?)(?:\.|,|$)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, transcript, re.IGNORECASE)
            if matches:
                time_str = matches[0].strip()
                # Clean any Unicode characters
                time_str = time_str.encode('ascii', 'ignore').decode('ascii')
                
                # Parse days
                days = self._extract_days(time_str)
                
                # Parse times
                start_time = self._extract_time(time_str)
                end_time = self._extract_time(time_str)
                
                # Parse timezone
                timezone = self._extract_timezone(time_str)
                
                return {
                    'days': days,
                    'start': start_time,
                    'end': end_time,
                    'timezone': timezone
                }
        
        return None

    def _extract_days(self, time_str: str) -> List[str]:
        """Extract days from time string"""
        # Clean any Unicode characters
        time_str = time_str.encode('ascii', 'ignore').decode('ascii')
        
        day_mapping = {
            'monday': 'Mon', 'tuesday': 'Tue', 'wednesday': 'Wed',
            'thursday': 'Thu', 'friday': 'Fri', 'saturday': 'Sat', 'sunday': 'Sun',
            'mon': 'Mon', 'tue': 'Tue', 'wed': 'Wed', 'thu': 'Thu', 
            'fri': 'Fri', 'sat': 'Sat', 'sun': 'Sun'
        }
        
        days_found = set()
        for full_day, short_day in day_mapping.items():
            if full_day.lower() in time_str.lower():
                days_found.add(short_day)
        
        return list(days_found) if days_found else ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
        
    def _extract_time(self, time_str: str) -> str:
        """Extract time from string"""
        # Clean any Unicode characters
        time_str = time_str.encode('ascii', 'ignore').decode('ascii')
        
        # Extract time patterns
        import re
        time_patterns = [
            r'(\d{1,2})\s*([AP]M|[AP]P)\s*',
            r'(\d{1,2})\s*:\s*(\d{2})\s*(?:[AP]M|[AP]P)?',
            r'(\d{1,2})\s*(?:[AP]M|[AP]P)'
        ]
        
        for pattern in time_patterns:
            match = re.search(pattern, time_str, re.IGNORECASE)
            if match:
                if match.group(2):  # Has AM/PM
                    hour = int(match.group(1))
                    minute = match.group(2) if len(match.groups()) > 2 else "00"
                    period = match.group(2).upper()
                    return f"{hour:02d}:{minute}"
                else:  # 24-hour format
                    return match.group(1).strip()
        
        return "09:00"  # Default
        
    def _extract_timezone(self, tz_str: str) -> str:
        """Extract timezone from string"""
        # Clean any Unicode characters
        tz_str = tz_str.encode('ascii', 'ignore').decode('ascii')
        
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
        
        # Extract timezone - DISABLED FOR NOW
        # for pattern in tz_patterns:
        #     if re.search(pattern, time_str, re.IGNORECASE):
        #         tz_match = match.group(1).lower()
        #         result['timezone'] = self._map_timezone(tz_match)
        #         break
        result['timezone'] = 'America/New_York'  # Default
        
        return result

    def _extract_emergency_definition(self, transcript: str) -> Optional[List[str]]:
        """Extract emergency definition from transcript"""
        import re
        
        # Look for explicit emergency definitions
        patterns = [
            r'emergencies?\s+(?:include|are|is)\s+:?\s*([^,.]+?)(?:\.|,|$)',
            r'what\s+constitutes?\s+an?\s+emergency\s*:?\s*([^,.]+?)(?:\.|,|$)',
            r'emergency\s+situations?\s+(?:include|are)\s*:?\s*([^,.]+?)(?:\.|,|$)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, transcript, re.IGNORECASE)
            if matches:
                emergency_text = matches[0].strip()
                # Split by common separators
                emergencies = re.split(r'[,;]|\s+and\s+|\s+or\s+', emergency_text)
                return [e.strip() for e in emergencies if e.strip()]
        
        return None

    def _extract_emergency_routing(self, transcript: str) -> Optional[Dict[str, Any]]:
        """Extract emergency routing rules"""
        import re
        
        routing = {}
        
        # Primary contact
        phone_patterns = [
            r'emergency\s+(?:calls?|contact|number)\s+(?:is|are|goes?\s+to)\s*:?\s*([+()0-9\s-]{10,})',
            r'for\s+emergencies?\s+(?:call|contact)\s*:?\s*([+()0-9\s-]{10,})',
            r'emergency\s+(?:line|hotline)\s*:?\s*([+()0-9\s-]{10,})'
        ]
        
        for pattern in phone_patterns:
            matches = re.findall(pattern, transcript, re.IGNORECASE)
            if matches:
                routing['primary_contact'] = re.sub(r'[^\d+]', '', matches[0])
                break
        
        # Transfer timeout
        timeout_patterns = [
            r'(?:transfer|wait)\s+(?:timeout|for)\s+(\d+)\s*(?:seconds?|secs?)',
            r'wait\s+(\d+)\s*(?:seconds?|secs?)\s+(?:before|for)\s+transfer'
        ]
        
        for pattern in timeout_patterns:
            matches = re.findall(pattern, transcript, re.IGNORECASE)
            if matches:
                routing['transfer_timeout_seconds'] = int(matches[0])
                break
        
        # Max retries
        retry_patterns = [
            r'(?:try|attempt|retry)\s+(\d+)\s+times?',
            r'maximum\s+(\d+)\s+(?:retries|attempts|tries)'
        ]
        
        for pattern in retry_patterns:
            matches = re.findall(pattern, transcript, re.IGNORECASE)
            if matches:
                routing['max_retries'] = int(matches[0])
                break
        
        return routing if routing else None

    def _extract_non_emergency_routing(self, transcript: str) -> Optional[Dict[str, Any]]:
        """Extract non-emergency routing rules"""
        import re
        
        routing = {}
        
        # Voicemail preference
        voicemail_patterns = [
            r'(?:non-?emergency|regular)\s+calls?\s+(?:go to|should go to)\s+voicemail',
            r'voicemail\s+(?:for|after)\s+(?:non-?emergency|regular)\s+calls?'
        ]
        
        for pattern in voicemail_patterns:
            if re.search(pattern, transcript, re.IGNORECASE):
                routing['voicemail'] = True
                break
        
        # Callback window
        callback_patterns = [
            r'callback\s+(?:within|in)\s+(\d+\s*(?:hours?|days?|business\s+days?))',
            r'call\s+back\s+(?:within|in)\s+(\d+\s*(?:hours?|days?|business\s+days?))',
            r'respond\s+(?:within|in)\s+(\d+\s*(?:hours?|days?|business\s+days?))'
        ]
        
        for pattern in callback_patterns:
            matches = re.findall(pattern, transcript, re.IGNORECASE)
            if matches:
                routing['callback_window'] = matches[0].strip()
                break
        
        return routing if routing else None

    def _extract_transfer_rules(self, transcript: str) -> Optional[Dict[str, Any]]:
        """Extract call transfer rules"""
        import re
        
        rules = {}
        
        # Default timeout
        timeout_patterns = [
            r'(?:default|standard)\s+transfer\s+timeout\s+(?:is|of)\s+(\d+)\s*(?:seconds?|secs?)',
            r'transfer\s+(?:timeout|wait)\s+(?:is|of)\s+(\d+)\s*(?:seconds?|secs?)'
        ]
        
        for pattern in timeout_patterns:
            matches = re.findall(pattern, transcript, re.IGNORECASE)
            if matches:
                rules['timeout_seconds'] = int(matches[0])
                break
        
        # Retry logic
        retry_patterns = [
            r'(?:retry|transfer)\s+logic\s+(?:is|should be)\s+(\w+)',
            r'(?:immediate|delayed|cascade)\s+(?:retry|transfer)'
        ]
        
        for pattern in retry_patterns:
            matches = re.findall(pattern, transcript, re.IGNORECASE)
            if matches:
                logic = matches[0].lower()
                if logic in ['immediate', 'delayed', 'cascade']:
                    rules['retry_logic'] = logic
                break
        
        return rules if rules else None

    def _extract_integration_constraints(self, transcript: str) -> Optional[List[str]]:
        """Extract integration constraints"""
        import re
        
        constraints = []
        
        # ServiceTrade constraints
        servicetrade_patterns = [
            r'never\s+create\s+(\w+)\s+jobs?\s+in\s+servicetrade',
            r'no\s+(\w+)\s+jobs?\s+in\s+servicetrade',
            r'don\'t\s+create\s+(\w+)\s+jobs?\s+in\s+servicetrade'
        ]
        
        for pattern in servicetrade_patterns:
            matches = re.findall(pattern, transcript, re.IGNORECASE)
            if matches:
                service_type = matches[0].lower()
                constraint = f"no_{service_type}_jobs_in_servicetrade"
                # Clean any Unicode characters
                constraint = constraint.encode('ascii', 'ignore').decode('ascii')
                constraints.append(constraint)
        
        # General constraints
        general_patterns = [
            r'(?:always|never)\s+([^,.]+?)(?:\.|,|$)',
            r'(?:do not|don\'t)\s+([^,.]+?)(?:\.|,|$)',
            r'must\s+(?:not|always)\s+([^,.]+?)(?:\.|,|$)'
        ]
        
        for pattern in general_patterns:
            matches = re.findall(pattern, transcript, re.IGNORECASE)
            for match in matches:
                constraint = match.strip()
                # Clean any Unicode characters
                constraint = constraint.encode('ascii', 'ignore').decode('ascii')
                if len(constraint) > 5 and len(constraint) < 100:
                    constraints.append(constraint)
        
        return constraints if constraints else None

    def _extract_address(self, transcript: str) -> Optional[str]:
        """Extract office address"""
        import re
        
        patterns = [
            r'(?:office|address|located)\s+(?:is|at)\s*:?\s*(\d+\s+[^,.]+?,\s*[A-Z]{2}\s*\d{5})',
            r'(\d+\s+[^,.]+?,\s*[A-Z]{2}\s*\d{5})'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, transcript)
            if matches:
                return matches[0].strip()
        
        return None

    def _normalize_time(self, time_str: str) -> str:
        """Normalize time string to 24-hour format"""
        time_str = time_str.strip().lower()
        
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
        
        if ':' in time_str:
            hour_min = time_str.split(':')
            if len(hour_min) == 2:
                return f"{int(hour_min[0]):02d}:{hour_min[1]}"
        
        return time_str

    def _map_timezone(self, tz_param: str) -> str:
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
        return mapping.get(tz_param, 'America/New_York')

    def apply_updates(self, v1_data: Dict[str, Any], updates: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
        """Apply updates to v1 configuration and track changes"""
        try:
            v1_memo = copy.deepcopy(v1_data['account_memo'])
            changes = []
            
            # Check for None values in v1_memo
            for key, value in v1_memo.items():
                if value is None:
                    print(f"Found None value in v1_memo for key: {key}")
            
            # Apply each update field
            for field, value in updates.items():
                if field in v1_memo:
                    old_value = v1_memo[field]
                    v1_memo[field] = value
                    changes.append(f"Updated {field}")
                else:
                    v1_memo[field] = value
                    changes.append(f"Added {field}")
            
            # Clear questions that were answered - TEMPORARILY DISABLED
            questions_or_unknowns = v1_memo.get('questions_or_unknowns') or []
            
            # Skip question processing for now to avoid Unicode issues
            print("Skipping question processing due to Unicode issues")
            
            # Update metadata
            v1_memo['version'] = 'v2'
            v1_memo['created_at'] = datetime.now().isoformat()
            v1_memo['source'] = 'onboarding'
            
            return v1_memo, changes
        except Exception as e:
            print(f"Error in apply_updates: {e}")
            import traceback
            traceback.print_exc()
            raise

    def generate_v2_agent_spec(self, v2_memo: Dict[str, Any], v1_agent_spec: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate v2 agent spec from updated memo"""
        from generate_agent_prompt import AgentPromptGenerator
        
        generator = AgentPromptGenerator()
        v2_spec = generator.generate_agent_spec(v2_memo)
        
        # Preserve any additional fields from v1 if they exist
        if v1_agent_spec:
            v2_spec['retell_agent_id'] = v1_agent_spec.get('retell_agent_id')
        
        return v2_spec

    def save_v2_configuration(self, account_id: str, v2_memo: Dict[str, Any], 
                            v2_spec: Dict[str, Any], changes: List[str], outputs_dir: str):
        """Save v2 configuration and changelog"""
        v2_path = Path(outputs_dir) / account_id / "v2"
        v2_path.mkdir(parents=True, exist_ok=True)
        
        # Save updated account memo
        with open(v2_path / "account_memo.json", 'w') as f:
            json.dump(v2_memo, f, indent=2)
        
        # Save updated agent spec
        with open(v2_path / "agent_spec.json", 'w') as f:
            json.dump(v2_spec, f, indent=2)
        
        # Save changelog
        changelog = {
            'account_id': account_id,
            'version_change': 'v1 -> v2',
            'timestamp': datetime.now().isoformat(),
            'changes': changes,
            'source': 'onboarding'
        }
        
        with open(v2_path / "changelog.json", 'w') as f:
            json.dump(changelog, f, indent=2)
        
        # Also save as markdown for readability
        with open(v2_path / "changes.md", 'w') as f:
            f.write(f"# Configuration Changes: {account_id}\n\n")
            f.write(f"**Version:** v1 → v2\n")
            f.write(f"**Timestamp:** {changelog['timestamp']}\n")
            f.write(f"**Source:** Onboarding Call/Form\n\n")
            f.write("## Changes\n\n")
            for change in changes:
                f.write(f"- {change}\n")

    def process_onboarding(self, account_id: str, transcript: str, outputs_dir: str = "outputs/accounts") -> bool:
        """Main processing function for onboarding updates"""
        try:
            # Load existing v1 configuration
            v1_data = self.load_v1_configuration(account_id, outputs_dir)
            if not v1_data:
                print(f"No v1 configuration found for account {account_id}")
                return False
            
            # Extract updates from onboarding
            updates = self.extract_onboarding_updates(transcript)
            if not updates:
                print("No updates extracted from onboarding transcript")
                return False
            
            # Apply updates
            try:
                v2_memo, changes = self.apply_updates(v1_data, updates)
            except Exception as e:
                print(f"Error in apply_updates: {e}")
                import traceback
                traceback.print_exc()
                return False
            
            # Generate v2 agent spec
            try:
                v2_spec = self.generate_v2_agent_spec(v2_memo, v1_data['agent_spec'])
            except Exception as e:
                print(f"Error in generate_v2_agent_spec: {e}")
                import traceback
                traceback.print_exc()
                return False
            
            # Save v2 configuration
            self.save_v2_configuration(account_id, v2_memo, v2_spec, changes, outputs_dir)
            
            print(f"Successfully processed onboarding for account {account_id}")
            print(f"Applied {len(changes)} changes")
            return True
            
        except Exception as e:
            print(f"Error processing onboarding for account {account_id}: {str(e)}")
            return False


def main():
    """Main function for testing"""
    updater = OnboardingUpdater()
    
    # Sample onboarding transcript
    sample_transcript = """
    Okay, let me confirm the details. Our business hours are Monday through Friday, 8 AM to 6 PM Eastern Time. 
    For emergencies, we consider sprinkler leaks, fire alarms, and any active fire situations as emergencies. 
    Emergency calls should go to our main line at (555) 911-2345. We want to wait 45 seconds before considering a transfer failed, 
    and we want to try 3 times maximum. For non-emergency calls, they can go to voicemail and we'll call back within 24 hours. 
    Important: never create sprinkler jobs in ServiceTrade - those need to be handled manually. 
    Our office address is 456 Safety Boulevard, NY 10002.
    """
    
    # This would normally be called with a real account_id
    success = updater.process_onboarding("test123", sample_transcript)
    print(f"Processing successful: {success}")


if __name__ == "__main__":
    main()
