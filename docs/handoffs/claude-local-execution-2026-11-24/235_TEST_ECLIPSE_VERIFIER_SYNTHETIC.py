# Reproduction of the 235 additional synthetic checks. Run alongside exact 233 tool.
import importlib.util, pathlib, tempfile, json, zipfile, copy, stat
spec=importlib.util.spec_from_file_location('verify', pathlib.Path(__file__).with_name('233_VERIFY_ECLIPSE_EXPORT.py')); v=importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
with tempfile.TemporaryDirectory(prefix='orgresource-233-synthetic-') as tmp:
 p=pathlib.Path(tmp); files={}
 for i in range(1,12): files[f'backend/src/main/resources/db/{"migration" if i<=7 else "cpx-migration"}/V{i}__fixture.sql']=f'-- synthetic {i}\n'.encode()
 for name,count in zip(['C3-28-Operations','C6a-Reporting','V7-Supplementary','CPX-Candidate'],[48,12,126,145]):files[f'postman/OrgResource-Extended-{name}.postman_collection.json']=json.dumps({'item':[{'request':{}}]*count}).encode()
 for i in range(202):files[f'backend/fixture/{i:03}.txt']=f'fictional {i}'.encode()
 manifest={'format':1,'productSha':v.PRODUCT,'files':[{'path':name,'blob':v.git_blob(data),'bytes':len(data)} for name,data in files.items()],'generated':['postman/.project']}
 files['postman/.project']=b'<projectDescription><name>postman</name><projects/><buildSpec/><natures/></projectDescription>'
 def archive(name,entries,prefix=''):
  path=p/name
  with zipfile.ZipFile(path,'w') as z:
   for n,d in entries.items():z.writestr((prefix+'/' if prefix else '')+n,d)
  return path
 a=archive('good.zip',files); mig,receipt=v.verify_export(a,manifest); assert receipt['files']==218 and receipt['postmanRequests']==331
 b=archive('prefix.zip',files,'OrgResource Software'); assert v.verify_export(b,manifest,'OrgResource Software')[1]['files']==218
 dist=p/'dist';(dist/'assets').mkdir(parents=True);(dist/'index.html').write_bytes(b'<html>synthetic</html>');(dist/'assets/index.js').write_bytes(b'// synthetic')
 jarfiles={'BOOT-INF/classes/'+k:val for k,val in mig.items()};jarfiles.update({'BOOT-INF/classes/static/'+x.relative_to(dist).as_posix():x.read_bytes() for x in dist.rglob('*') if x.is_file()});jarfiles['BOOT-INF/classes/Fixture.class']=b'\xca\xfe\xba\xbe\0\0\0A'
 jar=archive('good.jar',jarfiles); assert v.verify_jar(jar,mig,dist)['java21ApplicationClasses']==1
 tests=[]
 def refusal(label,call,code):
  try:call()
  except ValueError as e:assert str(e).startswith(code),(label,str(e),code); tests.append(label)
  else:raise AssertionError(label)
 def change_export(label,change,code):
  d=files.copy(); change(d); refusal(label,lambda:v.verify_export(archive(label+'.zip',d),manifest),code)
 change_export('extra',lambda d:d.update({'legacy.txt':b'x'}),'EXPORT_MEMBERSHIP')
 change_export('missing',lambda d:d.pop('backend/fixture/000.txt'),'EXPORT_MEMBERSHIP')
 change_export('changed_bytes',lambda d:d.update({'backend/fixture/000.txt':b'fictional X'}),'TRACKED_BLOB_MISMATCH')
 change_export('project_builder',lambda d:d.update({'postman/.project':b'<projectDescription><name>postman</name><buildSpec><buildCommand/></buildSpec></projectDescription>'}),'PROJECT_LINK_OR_BUILDER')
 refusal('wrapper_not_declared',lambda:v.verify_export(b,manifest),'EXPORT_MEMBERSHIP')
 def change_jar(label,change,code):
  d=jarfiles.copy();change(d);refusal(label,lambda:v.verify_jar(archive(label+'.jar',d),mig,dist),code)
 first=next(iter(mig)); change_jar('jar_missing_migration',lambda d:d.pop('BOOT-INF/classes/'+first),'JAR_MIGRATION_INVENTORY')
 change_jar('jar_changed_migration',lambda d:d.update({'BOOT-INF/classes/'+first:b'altered'}),'JAR_MIGRATION_BYTES')
 change_jar('jar_extra_static',lambda d:d.update({'BOOT-INF/classes/static/extra.js':b'wrong'}),'JAR_STATIC_INVENTORY')
 change_jar('jar_changed_static',lambda d:d.update({'BOOT-INF/classes/static/index.html':b'wrong'}),'JAR_STATIC_BYTES')
 change_jar('jar_old_class',lambda d:d.update({'BOOT-INF/classes/Fixture.class':b'\xca\xfe\xba\xbe\0\0\0\x34'}),'JAR_JAVA21_BYTECODE')
 with zipfile.ZipFile(p/'link.zip','w') as z:
  zi=zipfile.ZipInfo('link'); zi.create_system=3;zi.external_attr=(stat.S_IFLNK|0o777)<<16;z.writestr(zi,'target')
 with zipfile.ZipFile(p/'link.zip') as z:refusal('symlink',lambda:v.inventory(z),'NONREGULAR_ENTRY')
 print(json.dumps({'synthetic_positive':3,'synthetic_negative':len(tests),'negative_cases':tests,'archive_files':receipt['files'],'request_count':receipt['postmanRequests'],'migration_count':receipt['migrations'],'actual_product_archive':False}))
