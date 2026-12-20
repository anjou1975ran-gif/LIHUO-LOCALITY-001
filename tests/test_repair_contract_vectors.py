import json, os, subprocess, unittest, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
JS=ROOT/"tests"/"jcs_candidate.js"
S185=Path(os.environ.get("SOURCE_185","source185"))
S186=Path(os.environ.get("SOURCE_186","source186"))
MANIFESTS={
"S185":{"cognitive_port.py":"948d2c1d7aa6acf74bd587593e6171fc5ae81549","test_cognitive_port.py":"c5e491b9ca0f6d664e9c5c66606ed6c305d6e773","cognitive_resource.schema.json":"e4d38d61163fb160acb7195a52ed693d86a7a235","requirements-dev.txt":"a2066096ac21fb1b2ef77e1222a247bc1472e765"},
"S186":{"cognitive_port.py":"ddd15c82efb4b4cabcbbc3766face8ddf1180690","test_cognitive_port.py":"3bb0af609663c14db211d45ae372ea2d0b7e4c9d","cognitive_resource.schema.json":"e4d38d61163fb160acb7195a52ed693d86a7a235","requirements-dev.txt":"a2066096ac21fb1b2ef77e1222a247bc1472e765"}}
def pycanon(v):
 return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)
def jscanon(raw):
 return subprocess.run(["node",str(JS)],input=raw,text=True,capture_output=True,check=False)
class RepairContractVectors(unittest.TestCase):
 def test_four_blob_manifests(self):
  for name,root in (("S185",S185),("S186",S186)):
   for fn,expected in MANIFESTS[name].items():
    p=root/fn
    self.assertTrue(p.is_file(),f"missing {name}/{fn}")
    actual=hashlib.sha1(b"blob "+str(p.stat().st_size).encode()+b"\0"+p.read_bytes()).hexdigest()
    self.assertEqual(actual,expected,f"{name}/{fn}")
 def test_profile_envelope_not_implemented_in_frozen_sources(self):
  for root in (S185,S186):
   src=(root/"cognitive_port.py").read_text(encoding="utf-8")
   a=src.index("def compute_integrity_ref("); b=src.index("\ndef _verify_integrity_ref",a)
   body=src[a:b]
   self.assertIn("json.dumps(",body); self.assertIn("hashlib.sha256(payload)",body)
   for field in ("profile_id","profile_version","digest_algorithm"): self.assertNotIn(field,body)
   schema=json.loads((root/"cognitive_resource.schema.json").read_text())
   st=json.dumps(schema)
   self.assertNotIn("canonical_profile_id",st); self.assertNotIn("canonical_profile_version",st)
 def test_python_json_candidate_is_not_jcs_profile(self):
  for root in (S185,S186):
   src=(root/"cognitive_port.py").read_text(encoding="utf-8")
   self.assertIn("ensure_ascii=False, sort_keys=True",src)
   self.assertIn('separators=(",", ":"), allow_nan=False',src)
 def test_unicode_key_order_diverges(self):
  value={"\ue000":1,"\U00010000":2}
  py=pycanon(value); raw=json.dumps(value,ensure_ascii=True,separators=(",",":")); js=jscanon(raw)
  self.assertEqual(js.returncode,0,js.stderr); self.assertNotEqual(py,js.stdout)
  self.assertEqual(py,'{"\ue000":1,"𐀀":2}')
  self.assertEqual(js.stdout,'{"𐀀":2,"\ue000":1}')
 def test_number_rendering_diverges(self):
  raw='[1e-6,1e-7,-0.0,1e20,1e21]'; py=pycanon(json.loads(raw)); js=jscanon(raw)
  self.assertEqual(js.returncode,0,js.stderr)
  self.assertEqual(py,'[1e-06,1e-07,-0.0,1e+20,1e+21]')
  self.assertEqual(js.stdout,'[0.000001,1e-7,0,100000000000000000000,1e+21]')
  self.assertNotEqual(py,js.stdout)
 def test_duplicate_names_lost_by_default_map_parsers(self):
  raw='{"a":1,"a":2}'; py=json.loads(raw)
  code="let s='';process.stdin.on('data',x=>s+=x);process.stdin.on('end',()=>process.stdout.write(JSON.stringify(JSON.parse(s))))"
  js=subprocess.run(["node","-e",code],input=raw,text=True,capture_output=True)
  self.assertEqual(py,{"a":2}); self.assertEqual(js.returncode,0,js.stderr); self.assertEqual(js.stdout,'{"a":2}')
 def test_lone_surrogate_failure_stage(self):
  raw='"\\uD800"'; value=json.loads(raw)
  with self.assertRaises(UnicodeEncodeError): value.encode("utf-8")
  js=jscanon(raw); self.assertEqual(js.returncode,2); self.assertEqual(js.stderr,"INVALID_UNICODE")
 def test_normalization_not_implicit(self):
  a='"\\u00e9"'; b='"e\\u0301"'
  self.assertNotEqual(pycanon(json.loads(a)),pycanon(json.loads(b)))
  ja,jb=jscanon(a),jscanon(b)
  self.assertEqual(ja.returncode,0); self.assertEqual(jb.returncode,0); self.assertNotEqual(ja.stdout,jb.stdout)
 def test_profile_framing_collision_precedes_hash(self):
  a="a"+"bc"+"sha256"+"payload"; b="ab"+"c"+"sha256"+"payload"
  self.assertEqual(a,b)
 def test_negative_zero_and_nonfinite_need_policy(self):
  self.assertEqual(pycanon(json.loads("-0")),"0"); self.assertEqual(pycanon(json.loads("-0.0")),"-0.0")
  self.assertEqual(jscanon("-0.0").stdout,"0")
  with self.assertRaises(ValueError): pycanon(float("nan"))
  self.assertEqual(jscanon("1e400").returncode,2)
if __name__=="__main__": unittest.main(verbosity=2)
