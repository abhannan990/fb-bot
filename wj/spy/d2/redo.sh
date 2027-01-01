# redo.sh SHOT... : draw these shots again
node -e "const F=require('./film.js');F.PLAN.shots.forEach(([s,a],i)=>{const b=(F.PLAN.shots[i+1]||[0,F.END])[1];if(process.argv.slice(1).includes(s)){const A=Math.round(a*30),B=Math.round(b*30),n=Math.ceil((B-A)/2);console.log(s,A,A+n);console.log(s,A+n,B)}})" "$@" | xargs -P4 -L1 bash -c 'node render2.js /tmp/f2 $1 $2'
