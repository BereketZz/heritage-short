import { mkdir, writeFile } from 'node:fs/promises';
import { Buffer } from 'node:buffer';

// Original, deterministic felt-piano / sustained-tone score sketch, 68 sec.
// Notes are deliberately sparse so a later Amharic voice track has room.
const rate=44100, duration=68, frames=rate*duration;
const left=new Float32Array(frames), right=new Float32Array(frames);
const hz=m=>440*Math.pow(2,(m-69)/12);
const addNote=(midi,start,len,amp,pan=0,type='piano')=>{
  const begin=Math.floor(start*rate), end=Math.min(frames,Math.floor((start+len)*rate));
  const f=hz(midi), pl=Math.sqrt((1-pan)*.5), pr=Math.sqrt((1+pan)*.5);
  const attack=type==='pad'?1.1:.018, release=type==='pad'?1.8:.65;
  for(let n=begin;n<end;n++){
    const t=(n-begin)/rate, rem=(end-n)/rate;
    let env=Math.min(1,t/attack)*Math.min(1,rem/release);
    if(type==='piano') env*=Math.exp(-t*1.8);
    const trem=type==='pad'?(0.93+0.07*Math.sin(2*Math.PI*.19*t)):1;
    const fundamental=Math.sin(2*Math.PI*f*t);
    const partial=.24*Math.sin(2*Math.PI*f*2.006*t)+.09*Math.sin(2*Math.PI*f*3.01*t);
    const val=(fundamental+partial)*env*trem*amp;
    left[n]+=val*pl; right[n]+=val*pr;
  }
};

// Slow four-chord bed; soft voicing and gradual harmonic movement.
const chords=[
  {at:0,notes:[50,57,62]}, {at:16,notes:[47,54,59]},
  {at:32,notes:[43,50,55]}, {at:48,notes:[45,52,57]},
  {at:60,notes:[50,57,62]}
];
for(const c of chords) for(let i=0;i<c.notes.length;i++) addNote(c.notes[i],c.at,Math.min(18,68-c.at),.022,i*.17-.17,'pad');

// A restrained six-note theme, returning with a small lift in the final act.
const theme=[
  [2,74,2.3],[5,76,1.6],[8.5,81,3.2],[13,78,2.2],
  [18,76,2.5],[22,74,3.2],[27,71,2.3],
  [33,69,2.8],[37,71,2.0],[41,74,3.0],[46,76,2.3],
  [51,78,2.2],[55,81,3.6],[60,78,2.3],[63,74,3.6]
];
for(let i=0;i<theme.length;i++){
  const [at,note,len]=theme[i];
  addNote(note,at,len,.055,(i%4-1.5)*.16,'piano');
}
// Occasional low anchors; avoid a strong pulse under narration.
for(const [at,note] of [[0,38],[16,35],[32,31],[48,33],[60,38]]) addNote(note,at,5,.028,-.05,'piano');

// Smooth fade for the final end card and reduce peaks before PCM conversion.
const pcm=Buffer.alloc(frames*4); let peak=0;
for(let i=0;i<frames;i++){
  const t=i/rate, fadeIn=Math.min(1,t/2), fadeOut=Math.min(1,(duration-t)/4);
  let l=left[i]*fadeIn*fadeOut, r=right[i]*fadeIn*fadeOut;
  peak=Math.max(peak,Math.abs(l),Math.abs(r));
  pcm.writeInt16LE(0,i*4); pcm.writeInt16LE(0,i*4+2);
}
const gain=Math.min(.78,.72/Math.max(peak,.001));
for(let i=0;i<frames;i++){
  const t=i/rate, fadeIn=Math.min(1,t/2), fadeOut=Math.min(1,(duration-t)/4);
  const l=Math.tanh(left[i]*fadeIn*fadeOut*gain), r=Math.tanh(right[i]*fadeIn*fadeOut*gain);
  pcm.writeInt16LE(Math.round(l*32767),i*4); pcm.writeInt16LE(Math.round(r*32767),i*4+2);
}
const header=Buffer.alloc(44);
header.write('RIFF',0);header.writeUInt32LE(36+pcm.length,4);header.write('WAVE',8);
header.write('fmt ',12);header.writeUInt32LE(16,16);header.writeUInt16LE(1,20);
header.writeUInt16LE(2,22);header.writeUInt32LE(rate,24);header.writeUInt32LE(rate*4,28);
header.writeUInt16LE(4,32);header.writeUInt16LE(16,34);header.write('data',36);header.writeUInt32LE(pcm.length,40);
const out=new URL('../assets/music/score.wav',import.meta.url);await mkdir(new URL('../assets/music/',import.meta.url),{recursive:true});
await writeFile(out,Buffer.concat([header,pcm]));
console.log(`Wrote ${duration}s original instrumental score (${Math.round((44+pcm.length)/1024/1024)} MiB).`);
