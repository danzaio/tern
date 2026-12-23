const fs=require('fs');
const con=fs.openSync('\\\\.\\CONOUT$','r+');
fs.writeSync(con,'\x1b]2;omp\x07\x1b[?25l');
if(process.stdin.isTTY) process.stdin.setRawMode(true);
process.stdin.on('data',d=>{ if(d.length===1&&d[0]===3) process.exit(0); });
process.stdin.resume();
