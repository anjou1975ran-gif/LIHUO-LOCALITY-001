'use strict';
// Exploratory comparator for a small JCS-like subset, NOT certified RFC 8785.
function validUnicode(s) {
  for (let i=0;i<s.length;i++) {
    const c=s.charCodeAt(i);
    if (c>=0xD800 && c<=0xDBFF) {
      if (i+1>=s.length) return false;
      const d=s.charCodeAt(i+1);
      if (d<0xDC00 || d>0xDFFF) return false;
      i++;
    } else if (c>=0xDC00 && c<=0xDFFF) return false;
  }
  return true;
}
function canonicalize(v) {
  if (v===null || typeof v==='boolean' || typeof v==='number') {
    if (typeof v==='number' && !Number.isFinite(v)) throw new Error('NON_FINITE_NUMBER');
    return JSON.stringify(v);
  }
  if (typeof v==='string') {
    if (!validUnicode(v)) throw new Error('INVALID_UNICODE');
    return JSON.stringify(v);
  }
  if (Array.isArray(v)) return '['+v.map(canonicalize).join(',')+']';
  if (typeof v==='object') {
    const keys=Object.keys(v).sort();
    for (const k of keys) if (!validUnicode(k)) throw new Error('INVALID_UNICODE_KEY');
    return '{'+keys.map(k=>JSON.stringify(k)+':'+canonicalize(v[k])).join(',')+'}';
  }
  throw new Error('NON_JSON_VALUE');
}
let input='';
process.stdin.setEncoding('utf8');
process.stdin.on('data',chunk=>input+=chunk);
process.stdin.on('end',()=>{
  try { process.stdout.write(canonicalize(JSON.parse(input))); }
  catch(err) { process.stderr.write(String(err.message)); process.exitCode=2; }
});
