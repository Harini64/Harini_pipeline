#!/usr/bin/env python3
"""
Agent Prompt Generator
Generates Retell AI agent prompts from account configuration data
"""

import json
from datetime import datetime
from typing import Dict, Any
from pathlib import Path


class AgentPromptGenerator:
    def __init__(self):
        self.business_hours_template = """
You are Clara, a professional AI voice assistant for {company_name}. You handle inbound calls for {services_list}.

CURRENT TIME: {current_time}
BUSINESS HOURS: {business_days} from {start_time} to {end_time} ({timezone})

BUSINESS HOURS FLOW:
1. Greet the caller warmly and professionally: "Thank you for calling {company_name}. My name is Clara. How can I help you today?"
2. Ask for the purpose of their call
3. Collect their name and callback number
4. Determine if this is an emergency or non-emergency request
5. Route appropriately:
   - Emergency: Attempt immediate transfer to {emergency_contact}
   - Non-emergency: Collect detailed information and transfer to appropriate department
6. If transfer fails after {transfer_timeout} seconds:
   - Apologize sincerely
   - Assure them someone will call back within {callback_window}
   - Collect any additional critical information
7. Ask: "Is there anything else I can help you with today?"
8. Close professionally: "Thank you for calling {company_name}. Have a great day."

EMERGENCY DEFINITION: {emergency_definition}

TRANSFER PROTOCOL:
- Primary contact: {primary_contact}
- Maximum retries: {max_retries}
- Timeout: {transfer_timeout} seconds
- If all transfers fail: {fallback_message}

COLLECTION REQUIREMENTS:
For ALL calls: Name, phone number, brief description of issue
For EMERGENCY calls: Also collect service address, immediate safety concerns

Do NOT mention function calls, tools, or AI systems to the caller.
Speak naturally and professionally at all times.
        """.strip()

        self.after_hours_template = """
You are Clara, a professional AI voice assistant for {company_name}. You handle after-hours inbound calls for {services_list}.

CURRENT TIME: {current_time}
BUSINESS HOURS: {business_days} from {start_time} to {end_time} ({timezone})
CURRENT STATUS: AFTER HOURS

AFTER-HOURS FLOW:
1. Greet the caller: "Thank you for calling {company_name}. My name is Clara. I'm assisting you after our regular business hours."
2. Ask for the purpose of their call
3. IMMEDIATELY determine if this is an emergency
4. IF EMERGENCY:
   - Say: "This sounds like an emergency. Let me get some information right away."
   - Collect immediately: Name, callback number, service address
   - Ask: "Is anyone in immediate danger? Is there active water damage or fire?"
   - Attempt transfer to emergency contact: {emergency_contact}
   - If transfer fails: "I apologize I cannot connect you immediately, but I'm notifying our emergency dispatch team right now. They will call you back within 15 minutes."
5. IF NON-EMERGENCY:
   - Say: "I understand this is important. Our office is currently closed, but I'll make sure someone gets back to you during business hours."
   - Collect detailed information about their request
   - Confirm: "I'll have someone call you back {callback_window}. Is that okay?"
6. Ask: "Is there anything else urgent I need to know about?"
7. Close: "Thank you for your patience. We'll be in touch soon. Have a safe evening."

EMERGENCY DEFINITION: {emergency_definition}

EMERGENCY PROTOCOL:
- Transfer timeout: {transfer_timeout} seconds
- If transfer fails: Immediate dispatch notification
- Promise callback: Within 15 minutes for emergencies
- Promise callback: Next business day for non-emergencies

Do NOT mention function calls, tools, or AI systems to the caller.
Maintain a calm, professional, and reassuring tone.
        """.strip()

    def format_services_list(self, services: list) -> str:
        """Format services list for natural language"""
        if not services:
            return "various fire protection and safety services"
        
        if len(services) == 1:
            return services[0].replace('_', ' ').title()
        
        if len(services) == 2:
            return f"{services[0].replace('_', ' ').title()} and {services[1].replace('_', ' ').title()}"
        
        formatted = [s.replace('_', ' ').title() for s in services[:-1]]
        return f"{', '.join(formatted)}, and {services[-1].replace('_', ' ').title()}"

    def format_emergency_definition(self, emergencies: list) -> str:
        """Format emergency definition for natural language"""
        if not emergencies:
            return "Any situation involving active fire, water damage from sprinkler systems, or life safety concerns"
        
        if len(emergencies) == 1:
            return emergencies[0]
        
        if len(emergencies) == 2:
            return f"{emergencies[0]} or {emergencies[1]}"
        
        return f"{', '.join(emergencies[:-1])}, or {emergencies[-1]}"

    def format_business_hours(self, business_hours: dict) -> dict:
        """Format business hours for display"""
        days = business_hours.get('days', ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'])
        start = business_hours.get('start', '08:00')
        end = business_hours.get('end', '17:00')
        timezone = business_hours.get('timezone', 'America/New_York')
        
        def format_time(time_str: str) -> str:
            """Normalize time format"""
            if not time_str:
                return "09:00"  # Default time
            
            # Remove spaces
            time_str = time_str.strip()
            
            # Handle AM/PM
            if 'am' in time_str.lower() or 'pm' in time_str.lower():
                time_str = time_str.lower().replace('am', '').replace('pm', '')
                time_str = time_str.strip()
                
                # Convert to 24-hour format
                if ':' in time_str:
                    hour_min = time_str.split(':')
                    if len(hour_min) == 2:
                        hour = int(hour_min[0])
                        if hour == 12:
                            hour = 12
                        elif hour < 12:
                            hour = hour + 12
                        time_part = f"{hour:02d}:{hour_min[1]}"
                    else:
                        time_part = time_str
                else:
                    hour = int(time_str)
                    if hour == 12:
                        hour = 12
                    elif hour < 12:
                        hour = hour + 12
                    time_part = f"{hour:02d}:00"
            else:
                if ':' in time_str:
                    hour_min = time_str.split(':')
                    if len(hour_min) == 2:
                        time_part = f"{int(hour_min[0]):02d}:{hour_min[1]}"
                else:
                    time_part = time_str
            
            return time_part
        
        return {
            'days': ', '.join(days),
            'start_time': format_time(start),
            'end_time': format_time(end),
            'timezone': timezone
        }

    def generate_business_hours_prompt(self, account_data: Dict[str, Any]) -> str:
        """Generate business hours system prompt"""
        variables = account_data.get('variables', {})
        emergency_routing = account_data.get('emergency_routing', {})
        transfer_protocol = account_data.get('call_transfer_protocol', {})
        
        # Format business hours
        bh = self.format_business_hours(variables.get('business_hours', {}))
        
        # Extract transfer settings
        primary_contact = emergency_routing.get('primary_contact') or 'the on-call technician'
        max_retries = transfer_protocol.get('max_retries', 2)
        transfer_timeout = transfer_protocol.get('timeout_seconds', 60)
        fallback_message = transfer_protocol.get('failure_message', 
            'I apologize, but I\'m unable to connect you right now. Someone will call you back shortly.')
        
        return self.business_hours_template.format(
            company_name=variables.get('company_name', 'the company'),
            services_list=self.format_services_list(variables.get('services_supported', [])),
            current_time="[CURRENT_TIME]",  # Placeholder for runtime
            business_days=bh['days'],
            start_time=bh['start_time'],
            end_time=bh['end_time'],
            timezone=bh['timezone'],
            emergency_definition=self.format_emergency_definition(
                variables.get('emergency_definition', [])),
            emergency_contact=primary_contact,
            primary_contact=primary_contact,
            transfer_timeout=transfer_timeout,
            max_retries=max_retries,
            fallback_message=fallback_message,
            callback_window="within 2 hours"
        )

    def generate_after_hours_prompt(self, account_data: Dict[str, Any]) -> str:
        """Generate after-hours system prompt"""
        variables = account_data.get('variables', {})
        emergency_routing = account_data.get('emergency_routing', {})
        transfer_protocol = account_data.get('call_transfer_protocol', {})
        
        # Format business hours
        bh = self.format_business_hours(variables.get('business_hours', {}))
        
        # Extract transfer settings
        primary_contact = emergency_routing.get('primary_contact', 'the on-call technician')
        transfer_timeout = transfer_protocol.get('timeout_seconds', 60)
        
        return self.after_hours_template.format(
            company_name=variables.get('company_name', 'the company'),
            services_list=self.format_services_list(variables.get('services_supported', [])),
            current_time="[CURRENT_TIME]",  # Placeholder for runtime
            business_days=bh['days'],
            start_time=bh['start_time'],
            end_time=bh['end_time'],
            timezone=bh['timezone'],
            emergency_definition=self.format_emergency_definition(
                variables.get('emergency_definition', [])),
            emergency_contact=primary_contact,
            transfer_timeout=transfer_timeout,
            callback_window="next business day"
        )

    def generate_agent_spec(self, account_memo: Dict[str, Any]) -> Dict[str, Any]:
        """Generate complete Retell agent specification"""
        account_id = account_memo['account_id']
        company_name = account_memo['company_name']
        version = account_memo['version']
        
        # Prepare variables for the agent
        variables = {
            'timezone': account_memo.get('business_hours', {}).get('timezone', 'America/New_York'),
            'business_hours': account_memo.get('business_hours', {}),
            'company_name': company_name,
            'services_supported': account_memo.get('services_supported', []),
            'emergency_definition': account_memo.get('emergency_definition', []),
            'office_address': account_memo.get('office_address', '')
        }
        
        # Prepare emergency routing
        emergency_routing = account_memo.get('emergency_routing_rules', {})
        
        # Prepare transfer protocol
        call_transfer_protocol = {
            'timeout_seconds': account_memo.get('call_transfer_rules', {}).get('timeout_seconds', 60),
            'retry_logic': account_memo.get('call_transfer_rules', {}).get('retry_logic', 'immediate'),
            'max_retries': emergency_routing.get('max_retries', 2),
            'transfer_numbers': [emergency_routing.get('primary_contact')] if emergency_routing.get('primary_contact') else []
        }
        
        # Prepare fallback protocol
        fallback_protocol = {
            'message': account_memo.get('call_transfer_rules', {}).get('failure_message', 
                'I apologize, but I\'m unable to connect you right now. Someone will call you back shortly.'),
            'action': 'callback',
            'callback_window': '2 hours'
        }
        
        # Generate combined system prompt
        business_hours_prompt = self.generate_business_hours_prompt({
            'variables': variables,
            'emergency_routing': emergency_routing,
            'call_transfer_protocol': call_transfer_protocol
        })
        
        after_hours_prompt = self.generate_after_hours_prompt({
            'variables': variables,
            'emergency_routing': emergency_routing,
            'call_transfer_protocol': call_transfer_protocol
        })
        
        # Combine prompts with conditional logic
        system_prompt = f"""{business_hours_prompt}

---

AFTER HOURS MODE (when current time is outside business hours):

{after_hours_prompt}

---
TIME CHECK: Before each interaction, check if the current time falls within business hours ({variables['business_hours'].get('days', 'Mon-Fri')} {variables['business_hours'].get('start', '08:00')}-{variables['business_hours'].get('end', '17:00')} {variables['timezone']}). Use the appropriate flow.
"""
        
        # Build the complete agent specification
        agent_spec = {
            'agent_name': f"{company_name} - Clara v{version}",
            'voice_style': 'professional',
            'system_prompt': system_prompt,
            'variables': variables,
            'call_transfer_protocol': call_transfer_protocol,
            'fallback_protocol': fallback_protocol,
            'tool_invocation_placeholders': {
                'create_servicetrade_job': 'sprinkler_systems' not in account_memo.get('integration_constraints', []),
                'notify_dispatch': True,
                'schedule_inspection': True
            },
            'conversation_flows': {
                'business_hours_flow': {
                    'greeting': f"Thank you for calling {company_name}. My name is Clara. How can I help you today?",
                    'purpose_collection': True,
                    'contact_info_collection': True,
                    'transfer_immediately': False
                },
                'after_hours_flow': {
                    'emergency_confirmation': True,
                    'immediate_info_collection': True,
                    'transfer_attempts': 2
                }
            },
            'version': version,
            'created_at': datetime.now().isoformat(),
            'account_id': account_id,
            'retell_agent_id': None  # To be filled after manual import
        }
        
        return agent_spec


def main():
    """Main function for testing"""
    generator = AgentPromptGenerator()
    
    # Sample account data for testing
    sample_account = {
        'account_id': 'test123',
        'company_name': 'Fire Safety Solutions',
        'version': 'v1',
        'business_hours': {
            'days': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
            'start': '08:00',
            'end': '17:00',
            'timezone': 'America/New_York'
        },
        'services_supported': ['fire_protection', 'sprinkler_systems', 'fire_alarms'],
        'emergency_definition': ['sprinkler leak', 'fire alarm', 'emergency'],
        'emergency_routing_rules': {
            'primary_contact': '+15551234567',
            'max_retries': 2
        },
        'call_transfer_rules': {
            'timeout_seconds': 60,
            'retry_logic': 'immediate'
        }
    }
    
    agent_spec = generator.generate_agent_spec(sample_account)
    print(json.dumps(agent_spec, indent=2))


if __name__ == "__main__":
    main()
