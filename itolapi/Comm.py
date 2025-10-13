"""
This file is for communication between this API and iTOL servers
This also processes and stores information returned from the server
"""
from __future__ import unicode_literals

import requests


class Comm:
    """
    This class handles communication between the API and the iTOL servers
    This also processes and stores information returned from the server
    """
    def __init__(self):
        """
        Initialize
        """
        self.upload_url = 'http://itol.embl.de/batch_uploader.cgi'
        self.export_url = 'http://itol.embl.de/batch_downloader.cgi'
        self.upload_output = ''
        self.export_output = ''
        self.tree_id = ''
        self.warnings = []

    @staticmethod
    def pull_out_files(params):
        """
        Pull out file objects so they can be fed into requests separately
        """
        new_params = {}
        files = {}
        for k,v in params.items():
            if hasattr(v, 'read'):
                files[k] = v
            else:
                new_params[k] = v
        return new_params, files

    def upload_tree(self, params):
        """
        Submit the File to Itol using api at self.upload_url
        params is the dictionary of variables that will be uploaded
        """
        params, files = Comm.pull_out_files(params)
        response = requests.post(self.upload_url, data=params, files=files)
        data = response.text
        self.upload_output = data
        good_upload = self.parse_upload()
        return good_upload

    def parse_upload(self):
        """
        Parse the raw returned output for uploading to iTOL
        The output is read from self.upload_output
        @return: True if the tree is uploaded successfully or successfully with warnings; False if error occured
        """
        if not self.upload_output:
            return False
    
        lines = self.upload_output.strip().split('\n')
    
        # Reset warnings for this parse
        self.warnings = []
    
        for line in lines:
            line = line.strip()
        
            # Check for success and extract tree ID
            if line.startswith('SUCCESS'):
                # Format is typically "SUCCESS: tree_id"
                parts = line.split(':', 1)
                if len(parts) > 1:
                    self.tree_id = parts[1].strip()
                return True
            
            # Check for warnings
            elif line.startswith('WARNING'):
                # Extract warning message
                parts = line.split(':', 1)
                if len(parts) > 1:
                    self.warnings.append(parts[1].strip())
                else:
                    self.warnings.append(line)
                
            # Check for errors
            elif line.startswith('ERROR') or line.startswith('FATAL'):
                return False
    
        # If we found warnings but no explicit success/error, check if we have a tree_id
        if self.warnings and self.tree_id:
            return True
        
        # If no clear success indicator was found, assume failure
        return False

    def export_image(self, params):
        """
        Submit an export request to Itol using api at self.export_url
        @return: true if connection was established to server
        """
        params, files = Comm.pull_out_files(params)
        response = requests.post(self.export_url, data=params, files=files)
        self.export_output = response.text
        return self.export_output

