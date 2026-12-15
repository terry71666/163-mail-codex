import sys,tempfile,asyncio
from pathlib import Path
from unittest.mock import patch,MagicMock
from email.message import EmailMessage
from email.parser import BytesParser
from email import policy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import netease_actions as a
a.SMTP['example.org']=('smtp.example.org',465)
tools=asyncio.run(a.server.list_tools())
print('TOOL NAMES',len(tools),[x.name for x in tools])
assert len(tools)==20
with tempfile.TemporaryDirectory() as tmp,patch.object(a,'ROOT',Path(tmp)),patch.object(a.mail,'load_binding',return_value={'address':'owner@example.org','login':'owner@example.org','code':'dummy'}),patch.object(a.smtplib,'SMTP_SSL') as smtp,patch.object(a,'fetch_original') as original,patch.object(a,'approve',return_value=False) as approve:
    test=EmailMessage()
    test['From']='sender@example.org'
    test['To']='owner@example.org,other@example.org'
    test['Message-ID']='<test@example.org>'
    test['Subject']='中文'
    test.set_content('演示正文')
    test.add_attachment(b'abc',maintype='application',subtype='octet-stream',filename='sample.bin')
    original.return_value=test
    assert a.list_attachments("INBOX",1,1)[0]['filename']=='sample.bin'
    assert a.read_attachment('INBOX',1,1,0)['base64']=='YWJj'
    reply=a.reply_draft('INBOX',1,1,'回复',True)
    assert reply['cc']==['other@example.org'] and reply['In-Reply-To']=='<test@example.org>'
    assert '演示正文' in a.forward_draft("INBOX",1,1,['recipient@example.org'])['body']
    draft=a.create_draft(['someone@example.org'],'Subject','body')
    key=draft['draft_id']
    a.update_draft(key,1,['to@example.org'],'标题','你好',[],['blind@example.org'])
    a.attach_to_draft(key,2,'中文.txt','YWJj')
    assert a.read_draft(key)['revision']==3 and len(a.list_drafts())==3
    for rev,ok in [(3,False),(1,True)]:
        try: a.send_draft(key,rev,ok)
        except ValueError: pass
        else: raise AssertionError('unguarded')
    assert not smtp.called
    assert a.send_draft(key,3,True)['state']=='cancelled' and not smtp.called
    approve.return_value=True
    conn=smtp.return_value
    conn.sendmail.return_value={}
    assert a.send_draft(key,3,True)['state']=='accepted'
    a.send_draft(key,3,True)
    assert conn.sendmail.call_count==1
    sender,rcpts,wire=conn.sendmail.call_args.args
    assert 'blind@example.org' in rcpts and b'blind@example.org' not in wire
    assert next(BytesParser(policy=policy.default).parsebytes(wire).iter_attachments()).get_filename()=='中文.txt'
    conn.sendmail.side_effect=OSError()
    for _ in range(2):assert a.send_draft(reply['draft_id'],1,True)['state']=='uncertain'
    assert conn.sendmail.call_count==2
    print('PASS local drafts, reply-all, forwarding, attachments, explicit confirmation, revisions, BCC, duplicate and uncertain delivery guards')

import install
import tomllib
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def handshake():
    for args, count in [([],4),(["--full"],20)]:
        config = StdioServerParameters(command=sys.executable, args=["-I","-B",str(a.ROOT / "netease_actions.py"), *args])
        async with stdio_client(config) as streams:
            async with ClientSession(*streams) as client:
                await client.initialize()
                names = {tool.name for tool in (await client.list_tools()).tools}
                assert len(names)==count and ("send_draft" in names) == bool(args)
                if not args:
                    assert names=={"list_folders","search_mail","read_mail","batch_read_mail"}
    print("PASS Codex-compatible stdio handshake in both modes")

async def reader():
    reader = a.make_reader()
    with patch.object(a.mail,"load_binding",return_value={"address":"owner@example.org","code":"fake"}), patch.object(a.mail,"connect") as connector:
        imap=connector.return_value.__enter__.return_value
        imap.select.return_value=("OK",[b"1"])
        imap.list.return_value=("OK",[])
        def uid(op,*args):
            if op=="SEARCH":
                return "OK",[b"55"]
            assert op=="FETCH" and "BODY.PEEK" in args[-1]
            return "OK",[(b"1 (UID 55 RFC822.SIZE 20)",test.as_bytes())]
        imap.uid.side_effect=uid
        for name,params,txt in [("list_folders",{},"INBOX"),("search_mail",{"subject":"中文"},"中文"),
                                ("read_mail",{"uid":55},"演示正文")]:
            reply=await reader.call_tool(name,params)
            assert txt in str(reply),reply
        imap.select.assert_called_with("INBOX",readonly=True)
        print("PASS simulated IMAP, Chinese subject and body, read-only access")

asyncio.run(reader())
asyncio.run(handshake())
with tempfile.TemporaryDirectory() as temp:
    for platform in ("win32","darwin"):
        root,exe=install.locations(platform,Path(temp)/"路径 Test")
        raw=b'model = "test"\r\n[mcp_servers.demo]\r\ncommand = "other"\r\n'
        updated=install.configure(raw,exe,True)
        assert updated.startswith(raw) and updated==install.configure(updated,exe,True)
        downgraded=install.configure(updated,exe,False)
        assert b"--full" not in downgraded
        assert tomllib.loads(downgraded.decode())["mcp_servers"]["mail163"]["args"][2]==str(root/"netease_actions.py")
        try: install.configure(b"[mcp_servers.mail163]\n",exe,True)
        except ValueError: pass
        else: raise AssertionError("conflict")
        cfg=Path(temp)/platform
        cfg.write_bytes(raw)
        with patch.object(a.mail,"vault") as mock:
            mock.return_value.get_password.side_effect=[None,json.dumps({"address":"example","code":"placeholder"})]
            install.commit(a.mail,"example","placeholder",cfg,raw,updated)
            assert cfg.read_bytes()==updated
        with patch.object(a.mail,"vault") as mock:
            mock.return_value.get_password.side_effect=["old",json.dumps({"address":"example","code":"placeholder"})]
            try: install.commit(a.mail,"example","placeholder",cfg,raw,updated)
            except RuntimeError: pass
            else: raise AssertionError("race")
            assert mock.return_value.set_password.call_args.args[-1]=="old"
print("PASS install paths, preserving settings, repeat setup, mode switch, conflict detection, rollback")

# No user credentials, cache, or actual mailbox needed for these checks.
import os
import reader as engine
from contextlib import closing

def cache_tests():
    with tempfile.TemporaryDirectory() as tmp, patch.object(engine, "cache_path", return_value=Path(tmp)/"cache.db") as path, patch.dict(os.environ, {"MAIL163_CACHE":"1"}):
        binding = {"address":"one@example.org","code":"test-app-password"}
        with closing(engine.TextCache(binding,"INBOX",1)) as cache:
            cache.put({11:{"body":"unique-message-in-test"}})
            assert cache.get([11])[11]["body"]=="unique-message-in-test"
        raw = path.return_value.read_bytes()
        assert all(t not in raw for t in (b"unique-message-in-test",b"test-app-password",b"one@example.org"))
        for b, f, v in [(binding,"INBOX",2),(binding,"Sent",1),(dict(binding,address="two@example.org"),"INBOX",1)]:
            with closing(engine.TextCache(b,f,v)) as cache:
                assert not cache.get([11])
        with closing(engine.TextCache(binding,"INBOX",1)) as cache:
            cache.db.execute("UPDATE entries SET payload=zeroblob(80)")
            assert not cache.get([11])
            cache.put({11:{"body":"ok"}})
        with patch.object(engine.time,"time",return_value=engine.time.time()+8*86400), closing(engine.TextCache(binding,"INBOX",1)) as cache:
            assert not cache.get([11])
        with patch.dict(os.environ,{"MAIL163_CACHE":"0"}), closing(engine.TextCache(binding,"INBOX",1)) as cache:
            assert cache.db is None
    print("PASS encrypted text cache, isolation, tampering, expiry and opt-out")

async def incremental():
    with tempfile.TemporaryDirectory() as tmp, patch.object(engine,"cache_path",return_value=Path(tmp)/"cache.db"), patch.dict(os.environ,{"MAIL163_CACHE":"1"}), patch.object(a.mail,"connect") as conn, patch.object(a.mail,"load_binding",return_value={"address":"one@example.org","code":"fake"}):
        client=conn.return_value.__enter__.return_value
        client.select.return_value=("OK",[b"3"])
        client.response.return_value=("UIDVALIDITY",[b"52"])
        keys=[1,2,3]
        fetched=[]
        lost=[True]
        def uid(op,*args):
            if op=="SEARCH":
                if lost and lost.pop():
                    raise engine.imaplib.IMAP4.abort("simulated disconnect")
                return "OK",[" ".join(map(str,keys)).encode()]
            assert op=="FETCH" and "BODY.PEEK" in args[-1]
            items=[]
            for n in map(int,args[0].split(",")):
                if n not in keys:continue
                msg=EmailMessage()
                msg["Subject"]="Receipt "+str(n)
                msg.set_content("课程通知 "+str(n))
                raw=msg.as_bytes()
                if "HEADER" not in args[-1]:
                    fetched.append(n)
                items.append((f"1 (UID {n} RFC822.SIZE {len(raw)})".encode(),raw))
            return "OK",items
        client.uid.side_effect=uid
        svc=a.make_reader()
        async def search(**more):
            return (await svc.call_tool("search_mail",dict(keyword="课程",include_body=True,**more)))[1]
        page=await search(limit=2)
        assert page["next_before_uid"]==2 and page["partial_search"]
        assert [x["uid"] for x in (await search(before_uid=2))["messages"]]==[1]
        assert fetched==[3,2,1]
        keys[:]=[2,3,4]
        assert [x["uid"] for x in (await search())["messages"]]==[4,3,2]
        assert fetched==[3,2,1,4] and conn.call_count==2
        params=dict(uids=[1,4,2],uidvalidity=52)
        r=(await svc.call_tool("batch_read_mail",params))[1]
        assert r["missing_uids"]==[1] and [x["uid"] for x in r["messages"]]==[4,2]
        assert len(fetched)==4
        client.response.return_value=("UIDVALIDITY",[b"53"])
        try: await svc.call_tool("batch_read_mail",params)
        except Exception as e: assert "版本" in str(e)
        else: raise AssertionError("ignored UIDVALIDITY")
        assert all(x.kwargs["readonly"] for x in client.select.call_args_list)
    print("PASS reconnect, incremental search, pagination, deleted mail and UIDVALIDITY")

assert engine.choose_part(b'(("text" "plain" ("charset" "GBK") NIL NIL "base64" 20 3)("application" "pdf" NIL NIL NIL "base64" 9999999) "mixed")')==("1","plain","gbk","base64",20)
cache_tests()
asyncio.run(incremental())
