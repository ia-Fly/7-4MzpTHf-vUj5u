cd /home/claude/ff6
export LOCAL_ROOT=/home/claude/ff6/planches
python3 rf2.py http://local/reel.html video out/part1.mp4 29.0 0 435 > out/r1.log 2>&1 &
python3 rf2.py http://local/reel.html video out/part2.mp4 29.0 14.5 870 > out/r2.log 2>&1 &
wait
echo done > out/render.done
