"""
Nordigen API Error Handling Utilities

This module provides comprehensive error handling for Nordigen API interactions,
including error message extraction, user-friendly error mapping, and connection status monitoring.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from requests.exceptions import HTTPError, RequestException

logger = logging.getLogger(__name__)


class NordigenError(Exception):
    """Base exception for Nordigen-related errors."""
    pass


class NordigenConnectionError(NordigenError):
    """Exception for connection-related errors."""
    pass


class NordigenAuthenticationError(NordigenError):
    """Exception for authentication-related errors."""
    pass


class NordigenRateLimitError(NordigenError):
    """Exception for rate limit errors."""
    pass


class NordigenEUAExpiredError(NordigenError):
    """Exception for expired End User Agreement errors."""
    pass


def extract_nordigen_error(exception: Exception) -> Dict[str, Any]:
    """
    Extract meaningful error information from Nordigen API exceptions.
    
    Args:
        exception: The exception caught from Nordigen API calls
        
    Returns:
        Dictionary containing user-friendly error information
    """
    error_info = {
        'error_type': 'unknown',
        'status_code': 500,
        'title': 'An unexpected error occurred',
        'message': 'Please try again later or contact support if the problem persists.',
        'technical_message': str(exception),
        'action_steps': [],
        'can_retry': False
    }
    
    try:
        if isinstance(exception, HTTPError):
            # Handle HTTPError with detailed response
            error_data = exception.args[0] if exception.args else {}
            
            if isinstance(error_data, dict):
                status_code = error_data.get('status', 500)
                response_data = error_data.get('response', {})
                
                error_info['status_code'] = status_code
                error_info['technical_message'] = str(error_data)
                
                # Extract error details from Nordigen response
                if isinstance(response_data, dict):
                    summary = response_data.get('summary', '')
                    detail = response_data.get('detail', '')
                    error_code = response_data.get('error_code', '')
                    
                    # Map specific error types
                    if 'EUA' in summary or 'End User Agreement' in summary:
                        error_info.update(_handle_eua_expired(response_data))
                    elif status_code == 401 or '401' in str(status_code):
                        error_info.update(_handle_authentication_error(response_data))
                    elif status_code == 403 or '403' in str(status_code):
                        error_info.update(_handle_forbidden_error(response_data))
                    elif status_code == 429 or '429' in str(status_code):
                        error_info.update(_handle_rate_limit_error(response_data))
                    elif status_code == 500 or '500' in str(status_code):
                        error_info.update(_handle_server_error(response_data))
                    else:
                        error_info.update(_handle_generic_error(response_data))
        
        elif isinstance(exception, RequestException):
            # Handle network-related errors
            error_info.update({
                'error_type': 'network_error',
                'title': 'Connection Error',
                'message': 'Unable to connect to Nordigen service. Please check your internet connection.',
                'technical_message': str(exception),
                'action_steps': [
                    'Check your internet connection',
                    'Try again in a few minutes',
                    'Contact support if the problem persists'
                ],
                'can_retry': True
            })
        
        elif isinstance(exception, NordigenError):
            # Handle custom Nordigen errors
            if isinstance(exception, NordigenEUAExpiredError):
                error_info.update({
                    'error_type': 'eua_expired',
                    'title': 'Bank Connection Expired',
                    'message': str(exception),
                    'action_steps': [
                        'Go to the Bank List page',
                        'Delete the expired connection',
                        'Create a new connection for your bank',
                        'Complete the bank authentication process',
                        'Assign your accounts'
                    ],
                    'can_retry': False
                })
            else:
                error_info.update({
                    'error_type': 'nordigen_error',
                    'title': 'Nordigen Error',
                    'message': str(exception),
                    'action_steps': [
                        'Try refreshing the page',
                        'Contact support if the problem persists'
                    ],
                    'can_retry': True
                })
        
        # Log the error for debugging
        logger.error(
            f"Nordigen API Error - Type: {error_info['error_type']}, "
            f"Status: {error_info['status_code']}, "
            f"Message: {error_info['technical_message']}",
            extra={'error_info': error_info}
        )
        
    except Exception as e:
        # Fallback if error extraction fails
        logger.error(f"Error extracting Nordigen error information: {str(e)}")
        error_info.update({
            'title': 'Error Processing Failed',
            'message': 'An error occurred while processing the error information. Please contact support.',
            'technical_message': f"Original error: {str(exception)}, Processing error: {str(e)}"
        })
    
    return error_info


def _handle_eua_expired(response_data: Dict[str, Any]) -> Dict[str, Any]:
    """Handle EUA (End User Agreement) expired errors."""
    summary = response_data.get('summary', '')
    detail = response_data.get('detail', '')
    
    # Extract expiration date if available
    expiration_date = None
    if 'expired at' in detail.lower():
        try:
            # Try to extract date from detail message
            import re
            date_match = re.search(r'expired at (\d{4}-\d{2}-\d{2}[^ ]*)', detail)
            if date_match:
                expiration_date = date_match.group(1)
        except:
            pass
    
    return {
        'error_type': 'eua_expired',
        'title': 'Bank Connection Expired',
        'message': 'Your bank connection has expired. You need to reconnect your account to continue accessing your data.',
        'technical_message': f"{summary}: {detail}",
        'action_steps': [
            'Go to the <a href="/nordigen/bank_list/">Bank List</a> page',
            'Find the expired connection and delete it',
            'Click "Connect additional account" for your bank',
            'Complete the bank authentication process',
            'Return to this page to access your data'
        ],
        'can_retry': False,
        'expiration_date': expiration_date
    }


def _handle_authentication_error(response_data: Dict[str, Any]) -> Dict[str, Any]:
    """Handle authentication errors."""
    summary = response_data.get('summary', 'Authentication failed')
    
    return {
        'error_type': 'authentication_error',
        'title': 'Authentication Error',
        'message': 'There was an authentication issue with your Nordigen connection.',
        'technical_message': summary,
        'action_steps': [
            'Try refreshing the page',
            'If the problem persists, try reconnecting your bank',
            'Contact support if you continue to experience issues'
        ],
        'can_retry': True
    }


def _handle_forbidden_error(response_data: Dict[str, Any]) -> Dict[str, Any]:
    """Handle forbidden/access denied errors."""
    summary = response_data.get('summary', 'Access denied')
    
    return {
        'error_type': 'forbidden_error',
        'title': 'Access Denied',
        'message': 'You do not have permission to access this resource.',
        'technical_message': summary,
        'action_steps': [
            'Verify your account permissions',
            'Check if your bank connection is still active',
            'Contact support if you believe this is an error'
        ],
        'can_retry': False
    }


def _handle_rate_limit_error(response_data: Dict[str, Any]) -> Dict[str, Any]:
    """Handle rate limit errors."""
    return {
        'error_type': 'rate_limit_error',
        'title': 'Too Many Requests',
        'message': 'You have made too many requests. Please wait a few minutes before trying again.',
        'technical_message': 'Rate limit exceeded',
        'action_steps': [
            'Wait a few minutes before trying again',
            'Reduce the frequency of your requests',
            'Contact support if you need higher rate limits'
        ],
        'can_retry': True,
        'retry_after': 60  # Suggested retry delay in seconds
    }


def _handle_server_error(response_data: Dict[str, Any]) -> Dict[str, Any]:
    """Handle server errors (500+)."""
    return {
        'error_type': 'server_error',
        'title': 'Service Unavailable',
        'message': 'The Nordigen service is currently unavailable. Please try again later.',
        'technical_message': 'Nordigen server error',
        'action_steps': [
            'Wait a few minutes and try again',
            'Check the Nordigen status page if available',
            'Contact support if the problem persists'
        ],
        'can_retry': True
    }


def _handle_generic_error(response_data: Dict[str, Any]) -> Dict[str, Any]:
    """Handle generic errors."""
    summary = response_data.get('summary', 'An error occurred')
    detail = response_data.get('detail', '')
    
    return {
        'error_type': 'generic_error',
        'title': 'Error Occurred',
        'message': summary or 'An error occurred while processing your request.',
        'technical_message': f"{summary}: {detail}" if detail else summary,
        'action_steps': [
            'Try refreshing the page',
            'Check your bank connection status',
            'Contact support if the problem persists'
        ],
        'can_retry': True
    }


def get_connection_status(requisition: Dict[str, Any]) -> Dict[str, Any]:
    """
    Determine the status of a Nordigen requisition/connection.
    
    Args:
        requisition: Requisition data from Nordigen API
        
    Returns:
        Dictionary containing status information
    """
    status = requisition.get('status', 'unknown')
    created = requisition.get('created', '')
    accounts = requisition.get('accounts', [])
    institution_id = requisition.get('institution_id', '')
    
    status_info = {
        'status': status,
        'is_active': status == 'LN' or status == 'SA',  # Linked or Scheduled
        'is_expired': status == 'EX' or status == 'RJ',  # Expired or Rejected
        'is_error': status not in ['LN', 'SA', 'EX', 'RJ', 'SU', 'UA'],
        'account_count': len(accounts),
        'institution_id': institution_id,
        'created_date': created,
        'display_name': _get_institution_display_name(institution_id),
        'status_class': _get_status_class(status),
        'status_text': _get_status_text(status)
    }
    
    # Check for potential EUA expiration (created ~90 days ago)
    if created and status_info['is_active']:
        try:
            created_date = datetime.fromisoformat(created.replace('Z', '+00:00'))
            days_old = (datetime.now(created_date.tzinfo) - created_date).days
            
            if days_old > 85:
                status_info['warning'] = 'eua_expiring_soon'
                status_info['days_until_expiration'] = 90 - days_old
            elif days_old > 90:
                status_info['warning'] = 'eua_expired'
                status_info['is_expired'] = True
        except:
            pass
    
    return status_info


def _get_institution_display_name(institution_id: str) -> str:
    """Get a user-friendly name for the institution."""
    institution_names = {
        'ALIOR_ALBPPLPW': 'Alior Bank',
        'MBANK_RETAIL_BREXPLPW': 'mBank',
        'REVOLUT_REVOLT21': 'Revolut',
        'PKO_BREXPLPW': 'PKO Bank Polski',
        'CITI_HANDLOWY_BREXPLPW': 'Citi Handlowy'
    }
    return institution_names.get(institution_id, institution_id)


def _get_status_class(status: str) -> str:
    """Get CSS class for status display."""
    status_classes = {
        'LN': 'status-active',      # Linked
        'SA': 'status-scheduled',   # Scheduled
        'EX': 'status-expired',     # Expired
        'RJ': 'status-rejected',    # Rejected
        'SU': 'status-success',     # Success
        'UA': 'status-pending'      # User Action Required
    }
    return status_classes.get(status, 'status-unknown')


def _get_status_text(status: str) -> str:
    """Get user-friendly status text."""
    status_texts = {
        'LN': 'Active',
        'SA': 'Scheduled',
        'EX': 'Expired',
        'RJ': 'Rejected',
        'SU': 'Success',
        'UA': 'Action Required'
    }
    return status_texts.get(status, 'Unknown')


def check_eua_expiration_warnings(requisitions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Check for EUA expiration warnings among requisitions.
    
    Args:
        requisitions: List of requisition data from Nordigen API
        
    Returns:
        List of requisitions that need attention
    """
    warnings = []
    
    for requisition in requisitions:
        created = requisition.get('created', '')
        status = requisition.get('status', '')
        
        if created and (status == 'LN' or status == 'SA'):
            try:
                created_date = datetime.fromisoformat(created.replace('Z', '+00:00'))
                days_old = (datetime.now(created_date.tzinfo) - created_date).days
                
                if days_old > 90:
                    warnings.append({
                        'requisition': requisition,
                        'warning_type': 'expired',
                        'message': 'Your bank connection has expired and needs to be renewed.',
                        'severity': 'error'
                    })
                elif days_old > 85:
                    warnings.append({
                        'requisition': requisition,
                        'warning_type': 'expiring_soon',
                        'message': f'Your bank connection will expire in {90 - days_old} days.',
                        'severity': 'warning',
                        'days_remaining': 90 - days_old
                    })
            except:
                pass
    
    return warnings


def format_nordigen_error_for_log(error_info: Dict[str, Any]) -> str:
    """
    Format error information for logging purposes.
    
    Args:
        error_info: Error information dictionary
        
    Returns:
        Formatted log message
    """
    return (
        f"Nordigen Error: {error_info['error_type']} | "
        f"Status: {error_info['status_code']} | "
        f"Title: {error_info['title']} | "
        f"Message: {error_info['message']} | "
        f"Technical: {error_info['technical_message']}"
    )