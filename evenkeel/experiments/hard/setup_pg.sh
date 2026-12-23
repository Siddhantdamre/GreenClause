set -e
B=$(ls -d /usr/lib/postgresql/*/bin); mkdir -p /tmp/epg; chown postgres /tmp/epg
su postgres -c "$B/initdb -D /tmp/epg/d -A trust >/dev/null"
cat >> /tmp/epg/d/postgresql.conf <<'C'
listen_addresses=''
unix_socket_directories='/tmp/epg'
shared_buffers=3GB
effective_cache_size=9GB
maintenance_work_mem=768MB
work_mem=64MB
random_page_cost=1.1
effective_io_concurrency=200
default_statistics_target=500
checkpoint_completion_target=0.9
wal_buffers=16MB
max_parallel_workers_per_gather=0
max_parallel_workers=0
jit=off
fsync=off
autovacuum=off
C
su postgres -c "$B/pg_ctl -D /tmp/epg/d -l /tmp/epg/log -w start" 
