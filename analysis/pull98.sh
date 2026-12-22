B="https://www.cbr.washington.edu/dart/cs/php/rpt/pitall_obs_de.php?queryName=pit_obs_de&outputFormat=csv&rear_type=W&span=no&startdate=1/1&enddate=12/31&summary=no"
for sp in 1 3; do
 for y in 1998 1999 2000 2001 2002 2003 2004 2005; do f=J-$sp-$y.csv; [ -s $f ] || curl -sL --max-time 900 "$B&year=$y&proj=LWG&species=$sp&run=Null&stage=J" -o $f; echo J $sp $y $(wc -l <$f); done
 for y in $(seq 1999 2009); do f=A-$sp-$y.csv; [ -s $f ] || curl -sL --max-time 900 "$B&year=$y&proj=GRA&species=$sp&run=Null&stage=A" -o $f; echo A $sp $y $(wc -l <$f); done
done
echo ALLDONE
