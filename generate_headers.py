# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import glob
from datetime import datetime
from jinja2 import Template

HEADER_TEMPLATE = '''\
# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    {% if current_year == 2025 %}2025{% else %}2025-{{ current_year }}{% endif %} RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
'''

def render_header():
    year = datetime.now().year
    tpl = Template(HEADER_TEMPLATE)
    return tpl.render(current_year=year)

def add_header_to_file(file_path, header):
    with open(file_path, 'r', encoding='utf-8') as f:
        contents = f.read()
    # Avoid duplicate header
    if header.strip() in contents:
        return
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(header + '\n' + contents)

if __name__ == "__main__":
    header = render_header()
    # You can change the glob pattern if needed (e.g., for specific folders)
    for file in glob.glob('**/*.py', recursive=True):
        add_header_to_file(file, header)
    print("Headers added to .py files.")
