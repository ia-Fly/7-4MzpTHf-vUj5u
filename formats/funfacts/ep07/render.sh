cd /home/claude/ff7
export LOCAL_ROOT=/home/claude/ff7/planches
python3 rf2.py http://local/reel.html video out/part1.mp4 26 0 390 > out/r1.log 2>&1 &
python3 rf2.py http://local/reel.html video out/part2.mp4 26 13 780 > out/r2.log 2>&1 &
wait
echo done > out/render.done
