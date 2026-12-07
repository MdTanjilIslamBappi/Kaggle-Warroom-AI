#!/bin/bash
# Download Learn datasets, each into its own dir under ~/kdata/learn/data/ (data only).
B=~/kdata/learn/data; mkdir -p $B
free_gb(){ df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9; }
ds(){ n=$1; shift; d=$B/$n; [ -e $d/.done ] && return; mkdir -p $d; echo "free C: $(free_gb) GB"; for t in 1 2 3; do kaggle datasets download "$@" -p $d --unzip >/dev/null 2>&1 && touch $d/.done && break; sleep 5; done; [ -e $d/.done ] && echo "OK $n $(du -sh $d|cut -f1)" || echo "FAIL $n $*"; }
comp(){ n=$1; shift; d=$B/$n; [ -e $d/.done ] && return; mkdir -p $d; for t in 1 2; do kaggle competitions download "$@" -p $d >/dev/null 2>&1 && touch $d/.done && break; sleep 5; done; (cd $d && for z in *.zip; do [ -e "$z" ] && unzip -oq "$z" && rm "$z"; done); [ -e $d/.done ] && echo "OK $n" || echo "FAIL $n $*"; }
comp home-data-for-ml-course -c home-data-for-ml-course
comp nyc-taxi-test -c new-york-city-taxi-fare-prediction -f test.csv
ds fe-course-data ryanholbrook/fe-course-data
ds hospital-readmissions dansbecker/hospital-readmissions
ds fifa-2018 mathan/fifa-2018-match-statistics
ds melbourne dansbecker/melbourne-housing-snapshot
ds kickstarter kemical/kickstarter-projects
ds building-permits aparnashastry/building-permit-applications-data -f Building_Permits.csv
ds earthquake usgs/earthquake-database
ds landslide nasa/landslide-events
ds police kwullum/fatal-police-shootings-in-the-us -f PoliceKillingsUS.csv
ds pakistan-ic zusmani/pakistanintellectualcapitalcs
ds wine-reviews zynicide/wine-reviews -f winemag-data-130k-v2.csv
ds data-for-datavis alexisbcook/data-for-datavis
ds things-on-reddit residentmario/things-on-reddit
ds youtube-ca datasnaek/youtube-new -f CAvideos.csv
ds youtube-gb datasnaek/youtube-new -f GBvideos.csv
ds powerlifting open-powerlifting/powerlifting-database -f openpowerlifting.csv
ds computer-vision-resources ryanholbrook/computer-vision-resources
ds car-or-truck ryanholbrook/car-or-truck
echo ALLDONE
