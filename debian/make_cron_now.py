#! /usr/bin/python3

"""
File: make_cron_now.py

This program modifies the file cron.c to output a new file cron_now.c, which
allows one to launch a not-daemonized cron-like process, which will trigger
once all cron jobs immediately, and exit. This program is useful for test
purpose.

Author: 2023 Georges Khaznadar <georgesk@debian.org>

License: GPL-2+
 This package is free software; you can redistribute it and/or modify
 it under the terms of the GNU General Public License as published by
 the Free Software Foundation; either version 2 of the License, or
 (at your option) any later version.
 .
 This package is distributed in the hope that it will be useful,
 but WITHOUT ANY WARRANTY; without even the implied warranty of
 MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 GNU General Public License for more details.
 .
 You should have received a copy of the GNU General Public License
 along with this program. If not, see <http://www.gnu.org/licenses/>
 .
 On Debian systems, the complete text of the GNU General
 Public License version 2 can be found in "/usr/share/common-licenses/GPL-2".
"""

import re

CRON_NOW_CODE = """\
{
	cron_db	database;
        char    *cs;

	ProgramName = argv[0];

	set_cron_uid();
	set_cron_cwd();

#if defined(POSIX)
	setenv("PATH", _PATH_DEFPATH, 1);
#endif

	/* Get the default locale character set for the mail
	* "Content-Type: ...; charset=" header
	*/
	setlocale(LC_ALL,""); /* set locale to system defaults or to
				that specified by any  LC_* env vars */
	setlocale(LC_COLLATE, "C"); /* Except for collation, since load_database() uses a-z */
	/* Except that "US-ASCII" is preferred to "ANSI_x3.4-1968" in MIME,
	* even though "ANSI_x3.4-1968" is the official charset name. */
	if ((cs = nl_langinfo(CODESET)) != 0L &&
			strcasecmp(cs, "ANSI_x3.4-1968") != 0)
		strncpy(cron_default_mail_charset, cs, MAX_ENVSTR);
	else
		strcpy( cron_default_mail_charset, "US-ASCII");


	database.head = NULL;
	database.tail = NULL;
	database.sys_mtime = (time_t) 0;
	database.user_mtime = (time_t) 0;
	database.sysd_mtime = (time_t) 0;
	load_database(&database);
	set_time(TRUE);
	run_reboot_jobs(&database);

	load_database(&database);
        find_jobs(clockTime, &database, TRUE, TRUE);
        /* jobs to be run (if any) are loaded. clear the queue */
	job_runqueue();
}
"""

def make_it(infile, outfile):
    """
    Reads the source code from infile, and copies it to outfile, except
    for function "main", which is modified on the fly.
    @param infile an open read-only stream with cron.c's source code
    @param outfile an open writable stream
    """
    cron = infile.read()
    m=re.search(r"int\s+main\s*\([^\)]*\)[^\{]*", cron)
    opening_brace_pos = m.end()
    # this is NO GRAMMATICAL ANALYSIS! we just count closing braces
    pos = opening_brace_pos + 1
    count = 0
    while count < 12:
        if cron[pos] == "}" :
            count += 1
        pos += 1
    closing_brace_pos = pos-1
    outfile.write(cron[:opening_brace_pos] +
                  CRON_NOW_CODE +
                  cron[closing_brace_pos + 1:])
    return

if __name__ == "__main__":
    with open("cron.c") as cron, open("cron_now.c", "w") as cron_now:
        make_it(cron, cron_now)
    print("Written cron_now.c")
