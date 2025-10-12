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
    
        for line in lines:
            line = line.strip()
            if line.startswith('SUCCESS'):
                # Extract tree ID if present
                parts = line.split()
                if len(parts) > 1:
                    self.tree_id = parts[1]
                return True
            elif line.startswith('WARNING'):
                # Collect warnings but continue processing
                self.warnings.append(line)
            elif line.startswith('ERR'):
                # Error occurred
                return False
    
        # If we collected warnings but no explicit SUCCESS/ERR, 
        # check if we have a tree_id from the response
        if self.warnings and self.tree_id:
            return True
    
        # If no clear success indicator and no tree_id, treat as error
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

