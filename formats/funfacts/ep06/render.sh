cd /home/claude/ff6
export LOCAL_ROOT=/home/claude/ff6/planches
mkdir -p v2/out
python3 rf2.py http://local/reel.html video v2/out/part1.mp4 29.4 0 441 > v2/out/r1.log 2>&1 &
python3 rf2.py http://local/reel.html video v2/out/part2.mp4 29.4 14.7 882 > v2/out/r2.log 2>&1 &
wait
echo done > v2/out/render.done
