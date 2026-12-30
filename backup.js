// Usage: node backup.js new-folder   Backs up every organization.
// Restore: stop the server, copy main.db to care.db and the other files into care.db.orgs/, remove any -wal/-shm files.
const fs=require('fs'),{DatabaseSync}=require('node:sqlite'),out=process.argv[2],main=process.env.DB||'care.db',dir=main+'.orgs';
if(!out)throw Error('Give a folder name for the backup');fs.mkdirSync(out,{recursive:true});
const files=[['main.db',main],...(fs.existsSync(dir)?fs.readdirSync(dir).filter(f=>f.endsWith('.db')).map(f=>[f,dir+'/'+f]):[])];
for(const [name,src] of files)new DatabaseSync(src,{readOnly:true}).prepare('vacuum into ?').run(out+'/'+name);console.log('Saved',files.length,'database(s) to',out);
