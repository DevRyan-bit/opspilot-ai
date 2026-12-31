# Runs beside PostgreSQL: one dump a day, keeping the newest $KEEP.
trap 'exit 0' TERM
umask 077
while true; do
  # Skip a database whose tables do not exist yet.
  if [ -z "$(find /backups -name '*.dump' -mmin -1440)" ] && [ "$(psql -tAc "select to_regclass('alembic_version') is not null" 2>/dev/null)" = t ]; then
    file=/backups/opspilot-$(date -u +%Y%m%dT%H%M%SZ)
    if pg_dump -Fc -f "$file.part" && mv "$file.part" "$file.dump"; then
      echo "saved $file.dump"
      ls -1t /backups/*.dump | tail -n "+$((KEEP + 1))" | xargs -r rm --
    else
      echo "backup FAILED; trying again in a minute" >&2
      rm -f "$file.part"
    fi
  fi
  sleep 60 & wait $!
done
