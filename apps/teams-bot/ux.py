"""Deterministic Teams draft routing; no AI, estate reads or engine decisions."""
import re
EXAMPLE = 'On Inventory Health, the Movement Units card on the Inventory Health page shows 308 when I select Coastal, issues only, and 15 to 18 September 2026. The stock app shows 262 units for those same movements. Why is the report 46 higher?'
def intent(text):
    t=text.strip().lower().strip('!?.,')
    if t in ('help','history','status','new'):return t
    if re.fullmatch(r'(hi|hello|hey|good morning|good evening|thanks|thank you|thankyou|ok|okay|great|bye)( dia)?',t):return 'greeting'
    if re.search(r'^(what can you do|what do you do|how (does (dia|it) work|do (you|i) (work|use))|who are you|what is dia)',t):return 'help'
    if not re.search(r'\d|\bblank\b',t) or not re.search(r'\b(report|dashboard|page|visual|card|table)\b|\b(in|on)\s+[A-Z]',text,re.I):return 'missing'
    return 'candidate'
def fields(text):
    def find(pattern):
        m=re.search(pattern,text,re.I);return m.group(1).strip(' ,.') if m else 'not given'
    return {'Report':find(r'^(?:in|on)\s+(.+?)(?:,|\s+on the)'),'Visual':find(r'(?:visual|card|table)\s+[\"]([^\"]+)[\"]') if '"' in text else find(r',\s*(?:the )?([^,.]+?)(?: card| visual| table)?(?: on the [^,.]+? page)?\s+(?:shows|is|reads)\s+[$]?\d'),
      'Filters':find(r'\b(?:select(?:ed)?|with|filters? (?:are|is))\s+(.+?)(?:\. |$)'),
      'Number seen':find(r'\b(?:shows?|is|reads)\s+([$]?[\d,]+(?:\.\d+)?%?)'),
      'Number expected':find(r'\b(?:expect(?:ed)?|app (?:shows?|totals|gives)|source (?:shows?|totals))\s+([$]?[\d,]+(?:\.\d+)?%?)')}
def text(s,**kw):return dict(type='TextBlock',text=str(s),wrap=True,**kw)
def button(title,action,**data):return dict(type='Action.Submit',title=title,associatedInputs='none',data=dict(action=action,**data))
def card(title,body=(),actions=()):return dict(type='AdaptiveCard',version='1.5',body=[text(title,size='Large',weight='Bolder'),*body],actions=list(actions))
def help_card(welcome=False):
    return card('Welcome to DIA' if welcome else 'How to ask DIA',[
      text('DIA traces disputed report numbers with read-only checks.'),text('How to ask',weight='Bolder'),
      text('Include the report and visual, filters, the number you see and what you expected.'),text(EXAMPLE),
      text('Your message is a draft. Nothing runs until you choose Start investigation. Live runs use the shared budget.',isSubtle=True)],
      [button('Try an example','example'),button('My investigations','history'),button('Help','help')])
def confirm(draft,identity,saved=None):
    body=[text(draft),text('Read back from your wording; not yet checked against the report.',isSubtle=True),
          dict(type='FactSet',facts=[dict(title=k,value=v) for k,v in fields(draft).items()])]
    actions=[button('Start investigation','start',draft_id=identity),button('Edit','edit',draft_id=identity)]
    if saved:
      body.append(text('A saved answer exists from '+saved['date']))
      actions=[button('Show saved answer','saved',draft_id=identity),button('Run live now','start',draft_id=identity),button('Edit','edit',draft_id=identity)]
    return card('Check your question',body,actions)
