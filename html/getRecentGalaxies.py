#!/usr/bin/env python3
"""

 Copyright 2026 Paul Willworth <ioscode@gmail.com>

 This file is part of Galaxy Harvester.

 Galaxy Harvester is free software: you can redistribute it and/or modify
 it under the terms of the GNU Affero General Public License as published by
 the Free Software Foundation, either version 3 of the License, or
 (at your option) any later version.

 Galaxy Harvester is distributed in the hope that it will be useful,
 but WITHOUT ANY WARRANTY; without even the implied warranty of
 MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 GNU Affero General Public License for more details.

 You should have received a copy of the GNU Affero General Public License
 along with Galaxy Harvester.  If not, see <http://www.gnu.org/licenses/>.

"""

import os
import sys
import dbSession
import pymysql
import cgi
from http import cookies
import ghShared
import ghLists
import dbShared
#

form = cgi.FieldStorage()
C = cookies.SimpleCookie()
errorstr = ''
try:
	C.load(os.environ['HTTP_COOKIE'])
except KeyError:
	errorstr = 'no cookies\n'

if errorstr == '':
	try:
		currentUser = C['userID'].value
	except KeyError:
		currentUser = ''
	try:
		sid = C['gh_sid'].value
	except KeyError:
		sid = form.getfirst('gh_sid', '')
else:
	currentUser = ''
	sid = form.getfirst('gh_sid', '')

# Get a session
logged_state = 0
sess = dbSession.getSession(sid)
if (sess != ''):
	logged_state = 1
	currentUser = sess

maxGalaxies = form.getfirst('maxGalaxies', '5')
# escape input to prevent sql injection
maxGalaxies = dbShared.dbInsertSafe(maxGalaxies)

# groupType determines the filtering method for narrowing down schematic list
filterStr = ''
joinStr = ''

conn = dbShared.ghConn()
# Some schematics are custom entered per galaxy but those with galaxyID 0 are for all
if maxGalaxies.isdigit():
	filterStr = filterStr + ' LIMIT {0}'.format(maxGalaxies)

# We output an unordered list or a bunch of select element options depending on listFormat
print('Content-type: text/html\n')
print('  <ul class="plain">')

cursor = conn.cursor()
if (cursor):
	sqlStr1 = 'SELECT galaxyName, website FROM tGalaxy WHERE galaxyState=1 ORDER BY galaxyID DESC' + filterStr

	cursor.execute(sqlStr1)
	row = cursor.fetchone()
	if (row == None):
		print('    <li><h3>No Galaxies Found</h3></li>')
	while (row != None):
		print('    <li>' + str(row[0]) + ': <a href="' + str(row[1]) + '">' + str(row[1]) + '</a></li>')
		row = cursor.fetchone()

	cursor.close()
conn.close()

print('  </ul>')
