"""
Document verification module for banking system
All operations use NumPy arrays for data manipulation
"""

import numpy as np
from .data import bank_data
from typing import Optional, Tuple, List
import datetime


class VerificationManager:
    """Handle document verification using NumPy arrays"""
    
    def __init__(self):
        self.data = bank_data
        self.required_documents = ['aadhaar', 'pan', 'passport', 'driving_license', 'voter_id']
    
    def submit_documents(self, customer_id: str, doc_type: str, doc_number: str) -> Tuple[bool, str]:
        """
        Submit documents for verification
        
        Args:
            customer_id: Customer ID
            doc_type: Document type (aadhaar, pan, passport, etc.)
            doc_number: Document number
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Validate customer exists
            customer_index = self.data.find_customer_index(customer_id)
            if customer_index is None:
                return False, "Customer not found"
            
            # Validate document type
            if doc_type not in self.required_documents:
                return False, f"Invalid document type. Must be one of: {', '.join(self.required_documents)}"
            
            # Validate document number
            if not doc_number or len(doc_number.strip()) < 5:
                return False, "Document number must be at least 5 characters long"
            
            # Check if document already exists for this customer
            existing_docs = np.where((self.data.document_customer_ids == customer_id) & 
                                    (self.data.document_types == doc_type))[0]
            
            if len(existing_docs) > 0:
                doc_index = existing_docs[0]
                current_status = self.data.document_statuses[doc_index]
                if current_status == 'verified':
                    return False, f"{doc_type.title()} document already verified"
                elif current_status == 'pending':
                    return False, f"{doc_type.title()} document already submitted and pending verification"
            
            # Add document using NumPy operations
            doc_id = self.data.add_document(customer_id, doc_type, doc_number.strip())
            
            return True, f"{doc_type.title()} document submitted successfully with ID: {doc_id}"
            
        except Exception as e:
            return False, f"Error submitting document: {str(e)}"
    
    def verify_documents(self, customer_id: str, doc_type: str, verification_status: str) -> Tuple[bool, str]:
        """
        Verify submitted documents
        
        Args:
            customer_id: Customer ID
            doc_type: Document type to verify
            verification_status: Verification status (verified, rejected)
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Validate customer exists
            customer_index = self.data.find_customer_index(customer_id)
            if customer_index is None:
                return False, "Customer not found"
            
            # Validate verification status
            valid_statuses = ['verified', 'rejected']
            if verification_status not in valid_statuses:
                return False, f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
            
            # Find document to verify
            doc_indices = np.where((self.data.document_customer_ids == customer_id) & 
                                  (self.data.document_types == doc_type))[0]
            
            if len(doc_indices) == 0:
                return False, f"No {doc_type} document found for this customer"
            
            doc_index = doc_indices[0]
            current_status = self.data.document_statuses[doc_index]
            
            if current_status == 'verified':
                return False, f"{doc_type.title()} document already verified"
            elif current_status == 'rejected':
                return False, f"{doc_type.title()} document already rejected"
            
            # Update document status using NumPy
            self.data.document_statuses[doc_index] = verification_status
            
            status_message = "verified" if verification_status == 'verified' else "rejected"
            return True, f"{doc_type.title()} document {status_message} successfully"
            
        except Exception as e:
            return False, f"Error verifying document: {str(e)}"
    
    def get_customer_documents(self, customer_id: str) -> List[dict]:
        """
        Get all documents for a customer
        
        Args:
            customer_id: Customer ID
            
        Returns:
            List of document dictionaries
        """
        try:
            documents = []
            # Find all document indices for this customer
            doc_indices = np.where(self.data.document_customer_ids == customer_id)[0]
            
            for i in doc_indices:
                documents.append({
                    'document_id': f"DOC{i:03d}",  # Generate a document ID
                    'document_type': self.data.document_types[i],
                    'document_number': self.data.document_numbers[i],
                    'status': self.data.document_statuses[i],
                    'submission_date': self.data.document_submission_dates[i]
                })
            
            return documents
            
        except Exception as e:
            print(f"Error getting customer documents: {str(e)}")
            return []
    
    def get_pending_verifications(self) -> List[dict]:
        """
        Get all documents pending verification
        
        Returns:
            List of pending document dictionaries
        """
        try:
            pending_docs = []
            # Find all pending documents
            pending_indices = np.where(self.data.document_statuses == 'pending')[0]
            
            for i in pending_indices:
                customer_id = self.data.document_customer_ids[i]
                customer_data = self.data.get_customer_data(customer_id)
                
                pending_docs.append({
                    'document_id': f"DOC{i:03d}",
                    'customer_id': customer_id,
                    'customer_name': customer_data['name'] if customer_data else 'Unknown',
                    'document_type': self.data.document_types[i],
                    'document_number': self.data.document_numbers[i],
                    'submission_date': self.data.document_submission_dates[i]
                })
            
            return pending_docs
            
        except Exception as e:
            print(f"Error getting pending verifications: {str(e)}")
            return []
    
    def is_customer_fully_verified(self, customer_id: str) -> Tuple[bool, List[str]]:
        """
        Check if customer is fully verified (has all required documents)
        
        Args:
            customer_id: Customer ID
            
        Returns:
            Tuple of (is_verified: bool, missing_documents: List[str])
        """
        try:
            # Get customer documents
            customer_docs = self.get_customer_documents(customer_id)
            
            # Check which required documents are verified
            verified_docs = []
            missing_docs = []
            
            for doc in customer_docs:
                if doc['status'] == 'verified':
                    verified_docs.append(doc['document_type'])
            
            # Find missing required documents
            for req_doc in self.required_documents:
                if req_doc not in verified_docs:
                    missing_docs.append(req_doc)
            
            is_fully_verified = len(missing_docs) == 0
            return is_fully_verified, missing_docs
            
        except Exception as e:
            print(f"Error checking verification status: {str(e)}")
            return False, self.required_documents
    
    def get_verification_summary(self, customer_id: str) -> dict:
        """
        Get verification summary for a customer
        
        Args:
            customer_id: Customer ID
            
        Returns:
            Verification summary dictionary
        """
        try:
            customer_docs = self.get_customer_documents(customer_id)
            
            if not customer_docs:
                return {
                    'total_documents': 0,
                    'verified_count': 0,
                    'pending_count': 0,
                    'rejected_count': 0,
                    'is_fully_verified': False,
                    'verification_percentage': 0.0
                }
            
            verified_count = len([doc for doc in customer_docs if doc['status'] == 'verified'])
            pending_count = len([doc for doc in customer_docs if doc['status'] == 'pending'])
            rejected_count = len([doc for doc in customer_docs if doc['status'] == 'rejected'])
            
            total_docs = len(customer_docs)
            verification_percentage = (verified_count / len(self.required_documents)) * 100
            
            is_fully_verified, missing_docs = self.is_customer_fully_verified(customer_id)
            
            return {
                'total_documents': total_docs,
                'verified_count': verified_count,
                'pending_count': pending_count,
                'rejected_count': rejected_count,
                'is_fully_verified': is_fully_verified,
                'verification_percentage': verification_percentage,
                'missing_documents': missing_docs
            }
            
        except Exception as e:
            print(f"Error getting verification summary: {str(e)}")
            return {
                'total_documents': 0,
                'verified_count': 0,
                'pending_count': 0,
                'rejected_count': 0,
                'is_fully_verified': False,
                'verification_percentage': 0.0
            }
    
    def get_all_documents(self) -> List[dict]:
        """
        Get all documents in the system
        
        Returns:
            List of all document dictionaries
        """
        try:
            all_docs = []
            
            for i in range(len(self.data.document_customer_ids)):
                customer_id = self.data.document_customer_ids[i]
                customer_data = self.data.get_customer_data(customer_id)
                
                all_docs.append({
                    'document_id': f"DOC{i:03d}",
                    'customer_id': customer_id,
                    'customer_name': customer_data['name'] if customer_data else 'Unknown',
                    'document_type': self.data.document_types[i],
                    'document_number': self.data.document_numbers[i],
                    'status': self.data.document_statuses[i],
                    'submission_date': self.data.document_submission_dates[i]
                })
            
            return all_docs
            
        except Exception as e:
            print(f"Error getting all documents: {str(e)}")
            return []
    
    def get_verification_statistics(self) -> dict:
        """
        Get verification statistics for the bank
        
        Returns:
            Verification statistics dictionary
        """
        try:
            total_docs = len(self.data.document_customer_ids)
            
            if total_docs == 0:
                return {
                    'total_documents': 0,
                    'verified_documents': 0,
                    'pending_documents': 0,
                    'rejected_documents': 0,
                    'verification_rate': 0.0
                }
            
            verified_count = len(np.where(self.data.document_statuses == 'verified')[0])
            pending_count = len(np.where(self.data.document_statuses == 'pending')[0])
            rejected_count = len(np.where(self.data.document_statuses == 'rejected')[0])
            
            verification_rate = (verified_count / total_docs) * 100
            
            return {
                'total_documents': total_docs,
                'verified_documents': verified_count,
                'pending_documents': pending_count,
                'rejected_documents': rejected_count,
                'verification_rate': verification_rate
            }
            
        except Exception as e:
            print(f"Error getting verification statistics: {str(e)}")
            return {
                'total_documents': 0,
                'verified_documents': 0,
                'pending_documents': 0,
                'rejected_documents': 0,
                'verification_rate': 0.0
            }
    
    def delete_document(self, customer_id: str, doc_type: str) -> Tuple[bool, str]:
        """
        Delete a document record
        
        Args:
            customer_id: Customer ID
            doc_type: Document type to delete
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Find document to delete
            doc_indices = np.where((self.data.document_customer_ids == customer_id) & 
                                  (self.data.document_types == doc_type))[0]
            
            if len(doc_indices) == 0:
                return False, f"No {doc_type} document found for this customer"
            
            doc_index = doc_indices[0]
            
            # Check if document is verified
            if self.data.document_statuses[doc_index] == 'verified':
                return False, "Cannot delete verified document"
            
            # Delete document using NumPy operations
            self.data.document_customer_ids = np.delete(self.data.document_customer_ids, doc_index)
            self.data.document_types = np.delete(self.data.document_types, doc_index)
            self.data.document_numbers = np.delete(self.data.document_numbers, doc_index)
            self.data.document_statuses = np.delete(self.data.document_statuses, doc_index)
            self.data.document_submission_dates = np.delete(self.data.document_submission_dates, doc_index)
            
            return True, f"{doc_type.title()} document deleted successfully"
            
        except Exception as e:
            return False, f"Error deleting document: {str(e)}"


# Global verification manager instance
verification_manager = VerificationManager()
