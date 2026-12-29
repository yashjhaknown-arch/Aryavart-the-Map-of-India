cd work/more/imd
g(){ for y in "$@"; do [ -s r$y.grd ] && [ $(stat -c %s r$y.grd) -ge 25425900 ] && continue; for k in 1 2 3; do curl -s --max-time 150 -o r$y.tmp --data "rain=$y" https://imdpune.gov.in/cmpg/Griddata/rainfall.php; [ $(stat -c %s r$y.tmp 2>/dev/null || echo 0) -ge 25425900 ] && { mv r$y.tmp r$y.grd; break; }; sleep 5; done; echo $y $(stat -c %s r$y.grd 2>/dev/null); done; }
g 2025 2024 2023 2022 2021 2019 2018 2017 2016 2015 2014 2013 2012 2011 2010 2009 2008 & g 1991 1992 1993 1994 1995 1996 1997 1998 1999 2000 2001 2002 2003 2004 2005 2006 2007 & wait; echo done
