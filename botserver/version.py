# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================

import subprocess
import os
import datetime
import platform
import socket
import logging

logger = logging.getLogger(__name__)


class VersionInfo:
    def __init__(self, repo_root=None):
        self.repo_root = repo_root or os.path.dirname(os.path.abspath(__file__))
        self.git_dir = os.path.join(self.repo_root, '..', '.git')

        self.version = self._get_git_version()
        self.branch = self._get_git_branch()
        self.commit_id = self._get_git_commit_id()
        self.commit_date = self._get_git_commit_date()
        self.build_time = self._get_build_time()
        self.hostname = socket.gethostname()
        self.python_version = platform.python_version()
        self.platform = platform.platform()
        logger.info(f"Detected software version\n{self}")

    def _run_git_command(self, args):
        try:
            return subprocess.check_output(
                ['git', f'--git-dir={self.git_dir}'] + args,
                stderr=subprocess.DEVNULL,
                text=True
            ).strip()
        except subprocess.CalledProcessError:
            return "unknown"

    def _get_git_version(self):
        return self._run_git_command(['describe', '--tags', '--always', 'HEAD'])

    def _get_git_branch(self):
        output = self._run_git_command(['branch'])
        for line in output.splitlines():
            if line.startswith('* '):
                return line[2:]
        return "unknown"

    def _get_git_commit_id(self):
        return self._run_git_command(['rev-parse', '--short', 'HEAD'])

    def _get_git_commit_date(self):
        return self._run_git_command(['log', '-1', '--format=%cd', '--date=iso'])

    def _get_build_time(self):
        return datetime.datetime.now().isoformat()

    def display_version(self):
        return f"{self.version} ({self.branch}, {self.commit_id})"

    def __str__(self):
        return (
            f"Version     : {self.version}\n"
            f"Branch      : {self.branch}\n"
            f"Commit ID   : {self.commit_id}\n"
            f"Commit Date : {self.commit_date}\n"
            f"Build Time  : {self.build_time}\n"
            f"Hostname    : {self.hostname}\n"
            f"Python      : {self.python_version}\n"
            f"Platform    : {self.platform}"
        )
