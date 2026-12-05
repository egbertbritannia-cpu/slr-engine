"""System 7 style menus. Only structured events cross into Python."""
import streamlit as st
from .context import HeaderEvent, WorkspaceContext
from .theme import font_styles

_header = st.components.v2.component(
    "slr_engine.mac_header",
    html='<nav aria-label="Quản lý dự án" class="bar"><span class="brand">SLR Engine</span><div class="menus"></div><span class="current"></span><span class="local">Chạy cục bộ</span></nav>',
    css=font_styles()+"""
    :host{display:block;position:relative;z-index:100;font-family:'ChiKareGo2 SLR',monospace;font-size:16px;color:#111;}
    *{box-sizing:border-box}.bar{height:36px;display:flex;align-items:center;gap:0;border-bottom:1px solid #111;background:white;padding:0 12px;}
    .brand{padding-right:20px;white-space:nowrap}.menus{height:100%;display:flex}.group{position:relative;height:100%}
    button{font:inherit;border:0;border-radius:0;color:#111;background:white;cursor:pointer;line-height:20px;}
    .trigger{height:100%;padding:0 14px;white-space:nowrap;max-width:min(420px,35vw);overflow:hidden;text-overflow:ellipsis}.trigger:hover,.trigger[aria-expanded=true]{background:#111;color:white;}
    button:focus-visible{outline:1px dotted currentColor;outline-offset:-4px;}
    .panel{position:absolute;top:100%;left:0;width:370px;max-width:calc(100vw - 100px);padding:5px 0;background:#fff;border:1px solid #111;box-shadow:2px 2px 0 #111;z-index:1000;}
    .panel[hidden]{display:none}.item{display:flex;width:100%;padding:6px 12px;text-align:left;gap:8px;overflow-wrap:anywhere;}
    .item:hover,.item:focus{background:#111;color:#fff}.check{width:16px;flex:0 0 16px}.rule{border-top:1px solid #bbb;margin:5px 10px;}
    .hint{font-family:'FindersKeepers SLR',monospace;font-size:24px;line-height:1.1;padding:8px 12px;color:#4a4624;background:#fffbc4;margin:4px 8px;}
    .current{margin-left:auto;max-width:38%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;padding-left:12px;}
    .local{margin-left:16px;border-left:1px solid #bbb;padding-left:14px;white-space:nowrap;}
    @media(max-width:1100px){.local{display:none}.current{max-width:28%}.trigger{padding:0 10px}}
    @media(max-width:700px){.current{display:none}.brand{padding-right:8px}.panel{width:300px}}
    """,
    js="""
    export default function({parentElement,data,setStateValue}) {
      const root=parentElement.querySelector('.bar'), menus=root.querySelector('.menus');
      const current=root.querySelector('.current');current.textContent=data.projectLabel||'Chưa chọn dự án';current.title=current.textContent;
      // Keep focused menu nodes stable across server reruns.
      const signature=JSON.stringify([data.projects,data.protocols,data.context]);
      if(menus.dataset.signature===signature)return;
      menus.dataset.signature=signature;menus.replaceChildren();
      const close=()=>{menus.querySelectorAll('.panel').forEach(x=>x.hidden=true);menus.querySelectorAll('.trigger').forEach(x=>x.setAttribute('aria-expanded','false'));};
      const emit=(action,value=null)=>{close();setStateValue('event',{event_id:crypto.randomUUID(),action,value});};
      function group(label){const g=document.createElement('div');g.className='group';const t=document.createElement('button');t.type='button';t.className='trigger';t.textContent=label;t.setAttribute('aria-haspopup','menu');t.setAttribute('aria-expanded','false');const panel=document.createElement('div');panel.className='panel';panel.setAttribute('role','menu');panel.setAttribute('aria-label',label);panel.hidden=true;g.append(t,panel);menus.append(g);
        function open(){close();panel.hidden=false;t.setAttribute('aria-expanded','true');}
        t.onclick=()=>{const was=panel.hidden;close();if(was)open();};t.onkeydown=e=>{if(e.key==='ArrowDown'){e.preventDefault();open();panel.querySelector('button')?.focus();}};
        g.onkeydown=e=>{const items=[...panel.querySelectorAll('button')];if(e.key==='Escape'){close();t.focus();}else if(['ArrowUp','ArrowDown'].includes(e.key)&&e.target!==t){e.preventDefault();let i=items.indexOf(e.target);items[(i+(e.key==='ArrowDown'?1:-1)+items.length)%items.length]?.focus();}};
        return panel;}
      function item(panel,label,action,value,checked=false){const b=document.createElement('button');b.type='button';b.className='item';b.setAttribute('role',action==='project'||action==='protocol'?'menuitemradio':'menuitem');if(b.getAttribute('role')==='menuitemradio')b.setAttribute('aria-checked',String(checked));const mark=document.createElement('span');mark.className='check';mark.setAttribute('aria-hidden','true');mark.textContent=checked?'✓':'';const text=document.createElement('span');text.textContent=label;b.append(mark,text);b.onclick=()=>emit(action,value);panel.append(b);}
      function hint(panel){const p=document.createElement('div');p.className='hint';p.textContent='Hãy lưu thay đổi trước khi chuyển dự án hoặc protocol. Nội dung chưa lưu có thể bị bỏ.';panel.append(p);}
      const projects=group('Dự án');item(projects,'Tạo dự án…','create_project',null);hint(projects);data.projects.forEach(p=>item(projects,p.label,'project',p.id,p.id===data.context.project_id));
      const protocols=group(data.protocolLabel||'Protocol');if(data.context.project_id){item(protocols,'Thiết lập / chỉnh sửa protocol…','screen','02');hint(protocols);data.protocols.forEach(p=>item(protocols,p.label,'protocol',p.id,p.id===data.context.protocol_id));}else{const p=document.createElement('div');p.className='hint';p.textContent='Tạo dự án để thiết lập protocol.';protocols.append(p);}
      // Element-local listener avoids accumulating document listeners on reruns.
      root.onfocusout=e=>{if(!root.contains(e.relatedTarget))close();};
    }
    """,
)


def render_header(projects: list[dict], protocols: list[dict], context: WorkspaceContext, *, key: str) -> HeaderEvent | None:
    result = _header(key=key, data={"projects":projects,"protocols":protocols,
        "context":vars(context),"projectLabel":next((p["label"] for p in projects if p["id"]==context.project_id),""),
        "protocolLabel":next(("Protocol: "+p["label"] for p in protocols if p["id"]==context.protocol_id),"")},
        default={"event":None}, on_event_change=lambda: None)
    value = result.event
    if not isinstance(value, dict):
        return None
    if set(value) != {"event_id", "action", "value"} or not isinstance(value.get("action"), str) or not (value.get("value") is None or isinstance(value.get("value"), str)):
        return None
    return HeaderEvent(**value)
