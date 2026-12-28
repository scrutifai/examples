#!/bin/bash
# bash /home/agent/team/input/kit/start.sh <label>   for example L1-W2. Run it again after a break: it keeps your work.
KIT=$(cd "$(dirname "$0")" && pwd); TEAM=${DESK_TEAM:-/home/agent/team}; L=${1:?Give your label: Lead, L1, L1-W1 ... L2-W3}
W=$HOME/work; [ "$(stat -f -c %T "$HOME")" = tmpfs ] && { mkdir -p "$TEAM/local/$L"; ln -sfn "$TEAM/local/$L" "$W"; } # a home in memory is too small
until [ -e "$TEAM/input/READY" ]; do echo "The kit is still being copied..."; sleep 5; done
mkdir -p "$W"; cd "$W" || exit 1
[ -f .unpacked ] || { echo "Unpacking the app..."; tar xzf "$KIT/app.tgz" && touch .unpacked || exit 1; }
X=$W/php/usr/lib/php/20240924
if [ ! -f env.sh ]; then
  mkdir -p ini bin; { echo "extension_dir=$X"; echo memory_limit=1G; echo zend_extension=opcache.so; echo "auto_prepend_file=$KIT/dns.php"; for e in mysqlnd pdo xml dom curl mbstring simplexml xmlreader xmlwriter xsl zip gd bcmath intl ldap pdo_sqlite sqlite3 mysqli pdo_mysql exif fileinfo iconv ctype tokenizer posix phar sockets ftp gettext calendar readline; do [ -f $X/$e.so ] && echo "extension=$e.so"; done; } > ini/a.ini
  ln -sf "$W/php/usr/bin/php8.4" bin/php; ln -sf "$W/php/usr/bin/sqlite3" bin/sqlite3
  printf '#!/bin/sh\nexec php %s/composer.phar "$@"\n' "$W" > bin/composer; printf '#!/bin/sh\nexec node %s/desk.mjs "$@"\n' "$KIT" > bin/desk
  printf '#!/bin/sh\nLD_LIBRARY_PATH=%s exec %s/mariadb/usr/bin/mariadb --no-defaults -uroot -S /tmp/db.sock "${@:-snipe}"\n' "$(find "$W/mariadb/usr/lib" -name '*.so*' -printf '%h\n' | sort -u | paste -sd:)" "$W" > bin/db
  sed -i '1s/sh$/bash/' bin/db; chmod +x bin/*
  echo "export PATH=$W/bin:\$PATH PHP_INI_SCAN_DIR=$W/ini" > env.sh; grep -q "$W/env.sh" ~/.bashrc 2>/dev/null || echo ". $W/env.sh" >> ~/.bashrc
fi
. ./env.sh; desk iam "$L"
cd app; git config user.name "$(desk iam "$L" | sed 's/You are the \(.*\) (.*/\1/')"; git config user.email "$(echo "$L" | tr 'A-Z' 'a-z')@team.example"
git remote add origin "$TEAM/repo.git" 2>/dev/null; git fetch -q origin && git branch -q -u origin/main main; cd ..
if ! curl -s -o /dev/null telnet://127.0.0.1:3306 -m 1 && [ ! -S /tmp/db.sock ]; then
  LD_LIBRARY_PATH=$(find mariadb/usr/lib -name '*.so*' -printf "$W/%h\n" | sort -u | paste -sd:) setsid nohup mariadb/usr/sbin/mariadbd --no-defaults --basedir=$W/mariadb/usr --datadir=$W/db --socket=/tmp/db.sock --port=3306 --bind-address=127.0.0.1 --innodb-buffer-pool-size=128M --innodb-log-file-size=48M --performance-schema=off --lc-messages-dir=$W/mariadb/usr/share/mysql > db.log 2>&1 &
fi
for i in $(seq 40); do db -e 'select 1' > /dev/null 2>&1 && break; sleep 0.5; done
up(){ curl -s -o /dev/null -m 2 "http://localhost:$1/$2"; }
up 8000 robots.txt || (cd app/public && PHP_CLI_SERVER_WORKERS=3 setsid nohup php -S 127.0.0.1:8000 ../server.php > "$W/serve.log" 2>&1 &)
up 4000 state || setsid nohup desk serve > board.log 2>&1 &
sleep 2; echo "App:   http://localhost:8000  $(curl -sL -o /dev/null -m 30 -w '%{http_code}' http://localhost:8000/login)"; echo "Board: http://localhost:4000  $(curl -s -o /dev/null -w '%{http_code}' http://localhost:4000/)"; echo "Code:  $W/app     In a new shell first: . $W/env.sh"
