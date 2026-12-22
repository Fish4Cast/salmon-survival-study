cd "$(dirname "$0")/dart_env"
for p in LWG LGS LMN IHR MCN JDA TDA BON PRD WAN RIS RRH WEL; do for y in $(seq 1985 2026); do f=$p-$y.csv; [ -s $f ] && continue
 curl -s --max-time 120 -o $f "https://www.cbr.washington.edu/dart/cs/php/rpt/river_daily.php?sc=1&outputFormat=csv&year=$y&proj=$p&span=no&startdate=1/1&enddate=12/31&keys=outflow&keys=spill&keys=tempc"; sleep 0.4; done; done
echo ALL DONE; ls | wc -l
