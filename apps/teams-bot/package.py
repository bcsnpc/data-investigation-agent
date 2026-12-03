"""Build an owner-only, personal-scope Teams package from the deployment receipt."""
import argparse,json,zipfile
from pathlib import Path
from PIL import Image,ImageDraw

def build(receipt,output):
    app=receipt['application']['appId'];output=Path(output);output.mkdir(parents=True,exist_ok=True)
    host='dia-demo-web.ashymoss-7544b38a.southcentralus.azurecontainerapps.io'
    notice='https://github.com/bcsnpc/data-investigation-agent/blob/teams-bot/docs/teams-privacy.md'
    manifest={'$schema':'https://developer.microsoft.com/en-us/json-schemas/teams/v1.24/MicrosoftTeams.schema.json',
      'manifestVersion':'1.24','version':'1.1.0','id':app,
      'developer':{'name':'Skynwhy','websiteUrl':'https://skynwhy.com','privacyUrl':notice,'termsOfUseUrl':notice+'#evaluation-use'},
      'name':{'short':'DIA','full':'DIA Data Investigation Agent'},
      'description':{'short':'Investigate disputed report numbers with read-only evidence.',
        'full':'Internal evaluation for allow-listed users. Send a report question, follow its progress, answer clarification questions and open the evidence in the DIA portal. Replays are labelled.'},
      'icons':{'color':'color.png','outline':'outline.png'},'accentColor':'#3A6FD8',
      'bots':[{'botId':app,'scopes':['personal'],'isNotificationOnly':False,'supportsFiles':True,
        'commandLists':[{'scopes':['personal'],'commands':[{'title':'help','description':'How to describe a report question'},{'title':'history','description':'Your last five investigations'},{'title':'status','description':'Check DIA readiness'},{'title':'new','description':'Draft a new investigation'}]}]}],
      'validDomains':[host],'defaultInstallScope':'personal'}
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    # Simple DIA mark, no external images or fonts.
    for name,size,bg,fg in [('color.png',192,'#3A6FD8','white'),('outline.png',32,(0,0,0,0),'white')]:
        im=Image.new('RGBA',(size,size),bg);d=ImageDraw.Draw(im);s=size/192
        d.line([(48*s,140*s),(48*s,52*s),(88*s,52*s),(133*s,76*s),(133*s,116*s),(88*s,140*s),(48*s,140*s)],fill=fg,width=max(2,int(12*s)),joint='curve')
        im.save(output/name)
    with zipfile.ZipFile(output/'dia-teams.zip','w',zipfile.ZIP_DEFLATED) as z:
        for name in ('manifest.json','color.png','outline.png'):z.write(output/name,name)
    return manifest

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    build(json.loads(a.receipt.read_bytes()),a.output);print(a.output/'dia-teams.zip')

