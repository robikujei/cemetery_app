from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION_START, WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'capstone_documentation'
OUT.mkdir(exist_ok=True)
ARCH = OUT / 'architecture.png'
INTEGRATION = OUT / 'integration.png'
DOCX = OUT / 'IT411_FinalProject_Cueme_Indig_Gejapon.docx'

def font(size=22, bold=False):
    names = ['C:/Windows/Fonts/arialbd.ttf'] if bold else ['C:/Windows/Fonts/arial.ttf']
    for n in names:
        if Path(n).exists(): return ImageFont.truetype(n, size)
    return ImageFont.load_default()

def diagram(path, title, columns, arrows):
    w, h = 1600, 900
    img = Image.new('RGB', (w,h), 'white'); d = ImageDraw.Draw(img)
    d.text((60,35), title, fill='#173d27', font=font(38, True))
    boxes = {}
    for x,y,bw,bh,label,color in columns:
        d.rounded_rectangle((x,y,x+bw,y+bh), radius=24, fill=color, outline='#173d27', width=3)
        lines = label.split('\n')
        total = len(lines)*30; yy=y+(bh-total)//2
        for line in lines:
            bb=d.textbbox((0,0),line,font=font(23, True)); tw=bb[2]-bb[0]
            d.text((x+(bw-tw)//2,yy),line,fill='#132018',font=font(23, True)); yy+=32
        boxes[label]=(x,y,bw,bh)
    for a,b,label in arrows:
        x,y,bw,bh=boxes[a]; x2,y2,bw2,bh2=boxes[b]
        p1=(x+bw,y+bh//2); p2=(x2,y2+bh2//2)
        d.line((p1,p2),fill='#4c6956',width=5)
        d.polygon([(p2[0],p2[1]),(p2[0]-18,p2[1]-10),(p2[0]-18,p2[1]+10)],fill='#4c6956')
        if label:
            mx=(p1[0]+p2[0])//2; my=(p1[1]+p2[1])//2-30
            d.rounded_rectangle((mx-60,my-5,mx+60,my+23),radius=6,fill='white')
            d.text((mx-52,my),label,fill='#365343',font=font(15,True))
    # Remove unused canvas margin so the diagram remains legible when fitted
    # to the report's A4 text width.
    img.crop((20, 15, 1650, 985)).save(path)

diagram(ARCH, 'GeoGrave System Architecture', [
    (60,250,270,160,'Users\nVisitors, Owners, Staff','#eaf4e7'),
    (450,180,330,300,'Flutter Web Application\nUI, Routing, State\nMaps and Reports','#d8ead5'),
    (910,90,300,160,'Supabase Auth\nRole sessions','#e8eef8'),
    (910,300,300,190,'Supabase Platform\nPostgres, Storage\nRealtime, Edge Functions','#e8eef8'),
    (1320,250,220,160,'Vercel\nHTTPS hosting','#fff2ce'),
], [
    ('Users\nVisitors, Owners, Staff','Flutter Web Application\nUI, Routing, State\nMaps and Reports','HTTPS'),
    ('Flutter Web Application\nUI, Routing, State\nMaps and Reports','Supabase Auth\nRole sessions','SDK'),
    ('Flutter Web Application\nUI, Routing, State\nMaps and Reports','Supabase Platform\nPostgres, Storage\nRealtime, Edge Functions','REST/Realtime'),
    ('Flutter Web Application\nUI, Routing, State\nMaps and Reports','Vercel\nHTTPS hosting','deploy'),
])

def integration_diagram(path):
    w, h = 1800, 1140
    img = Image.new('RGB', (w, h), 'white')
    d = ImageDraw.Draw(img)
    d.text((55, 32), 'GeoGrave Integration Diagram', fill='#173d27', font=font(42, True))
    d.text((57, 85), 'Solid arrows are application data flows. Dashed arrows are external spatial and device inputs.', fill='#365343', font=font(20))
    boxes = {}
    def box(key, x, y, bw, bh, label, color, dashed=False):
        boxes[key] = (x, y, bw, bh)
        if dashed:
            for offset in range(x, x+bw, 18):
                d.line((offset,y,min(offset+10,x+bw),y),fill='#567363',width=3)
                d.line((offset,y+bh,min(offset+10,x+bw),y+bh),fill='#567363',width=3)
            for offset in range(y, y+bh, 18):
                d.line((x,offset,x,min(offset+10,y+bh)),fill='#567363',width=3)
                d.line((x+bw,offset,x+bw,min(offset+10,y+bh)),fill='#567363',width=3)
        else:
            d.rounded_rectangle((x,y,x+bw,y+bh),radius=22,fill=color,outline='#173d27',width=3)
        lines=label.split('\n'); total=len(lines)*31; yy=y+(bh-total)//2
        for line in lines:
            bb=d.textbbox((0,0),line,font=font(22,True)); tw=bb[2]-bb[0]
            d.text((x+(bw-tw)//2,yy),line,fill='#132018',font=font(22,True)); yy+=32
    def arrow(a, b, label, dashed=False):
        x,y,bw,bh=boxes[a]; x2,y2,bw2,bh2=boxes[b]
        if x+bw <= x2:
            p1=(x+bw,y+bh//2); p2=(x2,y2+bh2//2)
        elif x2+bw2 <= x:
            p1=(x,y+bh//2); p2=(x2+bw2,y2+bh2//2)
        elif y+bh <= y2:
            p1=(x+bw//2,y+bh); p2=(x2+bw2//2,y2)
        else:
            p1=(x+bw//2,y); p2=(x2+bw2//2,y2+bh2)
        if dashed:
            length=max(1,((p2[0]-p1[0])**2+(p2[1]-p1[1])**2)**.5); steps=int(length/16)
            for i in range(0,steps,2):
                a1=i/steps; a2=min(1,(i+1)/steps)
                d.line((p1[0]+(p2[0]-p1[0])*a1,p1[1]+(p2[1]-p1[1])*a1,p1[0]+(p2[0]-p1[0])*a2,p1[1]+(p2[1]-p1[1])*a2),fill='#567363',width=4)
        else: d.line((p1,p2),fill='#365343',width=4)
        d.polygon([(p2[0],p2[1]),(p2[0]-15,p2[1]-9),(p2[0]-15,p2[1]+9)],fill='#365343')
        mx=(p1[0]+p2[0])//2; my=(p1[1]+p2[1])//2-20
        d.rounded_rectangle((mx-76,my-3,mx+76,my+21),radius=5,fill='white')
        d.text((mx-68,my),label,fill='#365343',font=font(15,True))
    box('users',45,400,250,165,'Users\nAdmin, Visitor,\nLot Owner, Gate Officer','#eaf4e7')
    box('client',385,300,340,360,'Flutter client\nRole portals, search,\nmap, QR, GPS, reports','#d8ead5')
    box('auth',865,130,300,140,'Supabase Auth\nHTTPS, JWT session','#e8eef8')
    box('db',865,350,300,190,'PostgREST and PostgreSQL\nLots, graves, burials,\nownership, logs, reports','#e8eef8')
    box('edge',865,650,300,140,'Edge Functions\nRegistration and admin users','#e8eef8')
    box('storage',1300,260,320,135,'Supabase Storage\nReceipt file reference','#e8eef8')
    box('realtime',1300,510,320,135,'Realtime\nPostgres change events','#e8eef8')
    box('qgis',75,800,270,135,'QGIS and controlled import\nLots, paths, GeoJSON','#fff2ce',True)
    box('osm',430,800,250,135,'OpenStreetMap tiles\nMap display','#fff2ce',True)
    box('gps',760,850,250,100,'Device GPS/browser\nLocation permission','#fff2ce',True)
    arrow('users','client','HTTPS')
    arrow('client','auth','HTTPS + JWT')
    arrow('client','db','HTTPS JSON')
    arrow('client','edge','HTTPS JSON')
    arrow('db','storage','receipt URL')
    arrow('realtime','client','WebSocket')
    arrow('qgis','db','GeoJSON',True)
    arrow('osm','client','map tiles',True)
    arrow('gps','client','coordinates',True)
    img.save(path)

integration_diagram(INTEGRATION)

def shade(cell, color):
    tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),color); tcPr.append(shd)

def set_cell(cell, text, bold=False):
    cell.text=''; p=cell.paragraphs[0]; r=p.add_run(str(text)); r.bold=bold; r.font.name='Arial'; r._element.rPr.rFonts.set(qn('w:eastAsia'),'Arial'); r.font.size=Pt(8.5)
    cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP

def table(doc, headers, rows, widths=None, font_size=8.5):
    t=doc.add_table(rows=1, cols=len(headers)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for i,h in enumerate(headers):
        set_cell(t.rows[0].cells[i],h,True); shade(t.rows[0].cells[i],'1F4E37')
        for run in t.rows[0].cells[i].paragraphs[0].runs: run.font.color.rgb=RGBColor(255,255,255)
    for n,row in enumerate(rows):
        cells=t.add_row().cells
        for i,value in enumerate(row):
            set_cell(cells[i],value)
            if n%2==1: shade(cells[i],'F2F7F1')
    if widths:
        for row in t.rows:
            for i,w in enumerate(widths): row.cells[i].width=Inches(w)
    doc.add_paragraph()
    return t

def heading(doc, text, level=1):
    p=doc.add_heading(text, level=level); p.paragraph_format.keep_with_next=True

def para(doc, text, bold_lead=None):
    p=doc.add_paragraph(); p.paragraph_format.line_spacing=1.5
    if bold_lead:
        r=p.add_run(bold_lead); r.bold=True
    p.add_run(text)
    return p

def bullet(doc, text):
    p=doc.add_paragraph(style='List Bullet'); p.paragraph_format.line_spacing=1.5; p.add_run(text)

def page_number(section):
    footer=section.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run('Page ')
    fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); footer._p.append(fld)

doc=Document(); sec=doc.sections[0]
sec.page_width=Inches(8.27); sec.page_height=Inches(11.69)
sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1)
for style in doc.styles:
    if not hasattr(style, 'font'):
        continue
    style.font.name='Arial'; style._element.rPr.rFonts.set(qn('w:eastAsia'),'Arial')
doc.styles['Normal'].font.size=Pt(12); doc.styles['Normal'].paragraph_format.space_after=Pt(6); doc.styles['Normal'].paragraph_format.line_spacing=1.5
for name,size in [('Title',18),('Heading 1',15),('Heading 2',13),('Heading 3',12)]:
    doc.styles[name].font.name='Arial'; doc.styles[name].font.size=Pt(size); doc.styles[name].font.color.rgb=RGBColor(31,78,55)
page_number(sec)

# Title page
for _ in range(4): doc.add_paragraph()
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run('GeoGrave: A GIS-Based Cemetery Mapping and Burial Information System with Spatial Hotspot Analysis'); r.bold=True; r.font.size=Pt(18); r.font.name='Arial'
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run('Capstone Integration Documentation'); r.font.size=Pt(16)
doc.add_paragraph()
for label,value in [('Presented to','Institute of Computing\nDavao del Norte State College\nPanabo City, Davao del Norte'),('In partial fulfillment of','IT411 Final Project Requirement'),('Submitted by','Rovic Jay M. Cueme\nRuby Jean V. Indig\nKaryl B. Gejapon'),('Section','[Section]'),('Instructor','[Instructor Name]'),('Date','December 2026')]:
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run(label+': ').bold=True; p.add_run(value)
doc.add_page_break()

heading(doc,'TABLE OF CONTENTS',1)
for item in ['Project Overview','Part I. Software Architecture','1.1 Architecture of the Whole System','1.2 Architectural Views (4+1 View Model)','1.3 Architectural Style and Why It Fits','1.4 Quality Attributes and Trade-offs','1.5 Table of Components','1.6 Design Decisions','1.7 Design Patterns in the Code','Part II. System Integration','2.1 Integration Approach','2.2 Integration Diagram','2.3 Integration Points','2.4 Service Contract and API Design','2.5 Middleware and Event Patterns','2.6 Integration Challenges Addressed','2.7 Integration Problems Met and Solutions','Part III. System Testing','3.1 Test Plan','3.2 Integration Point Coverage','3.3 System Test Log Sheet','3.4 Test Summary','Part IV. Deployment','4.1 Deployment Status','4.2 Security Measures','4.3 Operational Readiness and Known Limits','Appendix A. Test Accounts','Appendix B. Screenshots of Key Screens','Appendix C. Test Evidence and How to Repeat It']:
    para(doc,item)
doc.add_page_break()

heading(doc,'Project Overview',1)
para(doc,'GeoGrave is a GIS-based cemetery mapping and burial information system designed for a selected public cemetery in Panabo City. It responds to the limitations of paper records and manual grave maps by connecting mapped cemetery lots and grave locations with burial records, lot ownership, visitor activity, and administrative reporting. The system provides one operational dataset for administrators, gate officers, lot owners, visitors, and families who need to locate graves.')
para(doc,'The system integrates GIS mapping, searchable burial records, QR-based visitor logging, GPS-assisted route guidance along mapped walkways, lot occupancy monitoring, receipt-review payment requests, and spatial hotspot analysis. Visitors can search by deceased name, lot, block, or grave information; administrators manage cemetery data and reporting; gate officers record visits; and lot owners can view their assigned property and submit receipt evidence. The implementation uses a Flutter client, Supabase services, and Vercel hosting.')
heading(doc,'Project objectives aligned to the implemented modules',2)
table(doc,['Study objective','GeoGrave module or integration'],[
['Centralize cemetery and spatial records','Supabase tables for users, cemetery lots, graves, burial records, informants, ownership, visitor logs, map features, pathways, reports, and audit logs.'],
['Support grave search and visitor logging','Visitor search, QR flow, visitor logs, and gate-officer check-in workflow.'],
['Monitor occupancy, ownership, and lot demand','Admin map/lot management, ownership records, fixed prices, dashboards, and reports.'],
['Produce spatial and operational insights','DBSCAN burial-hotspot analysis, visitor calendar/trends, monthly ownership sales, CSV exports, and map-based reports.'],
['Guide visitors through mapped paths','Map layers, entrance route fallback, GPS permission handling, and shortest-path navigation utilities.'],
])

doc.add_page_break()
heading(doc,'PART I. SOFTWARE ARCHITECTURE',1)
heading(doc,'1.1 Architecture of the Whole System',2); doc.add_picture(str(ARCH),width=Inches(6.25)); doc.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
para(doc,'Figure 1. GeoGrave system architecture: client layers, managed backend services, data stores, and external interfaces.')
heading(doc,'1.2 Architectural Views (4+1 View Model)',2)
table(doc,['View','What it shows in GeoGrave'],[
['Logical','Four roles use a shared operational model: accounts, lots, graves, burial records, informants, ownerships, payments, visitor logs, reports, and audit records.'],
['Process','A visitor searches or scans a grave, the client retrieves matching operational data, and a check-in/log record is written. A payment request follows owner upload, admin review, and transaction recording.'],
['Development','The Flutter application is organized by screens, services, utilities, widgets, providers, and tests. Supabase functions isolate elevated account operations.'],
['Physical','A browser loads the Flutter web bundle from Vercel and connects over HTTPS to the hosted Supabase project.'],
['Scenarios','Role sign-in, visitor grave finding, crypt-face assignment, lot purchase/payment review, user management, reporting, and gate check-in tie the views together.'],
])
heading(doc,'1.3 Architectural Style and Why It Fits',2)
para(doc,'GeoGrave uses a client-server, layered architecture. The Flutter client contains the presentation, navigation, state-management, GIS map, QR, reports, and role-specific screens. Supabase provides Auth, PostgREST, Storage, Realtime, and Edge Functions, while PostgreSQL provides the persistent spatial and operational data layer. This style fits the system because visitors, gate officers, lot owners, and administrators need one authoritative dataset while sensitive authorization and account operations remain centralized on the backend.')
heading(doc,'1.4 Quality Attributes and Trade-offs',2)
table(doc,['Quality attribute','Decision and trade-off'],[
['Security and privacy','Use managed Auth, role routing, database constraints, protected Edge Functions, and audit records. This relies on correct Supabase policy/function configuration and secure environment administration.'],
['Usability','Use dedicated portals and shared UI patterns for each role. Role-specific navigation reduces cognitive load but requires route and sidebar tests for each screen size.'],
['Performance','Use pagination, deferred route loading, cached map layers, and server-side filtered queries. These reduce startup/browser cost but require careful cache invalidation.'],
['Data correctness','Model individual graves and crypt faces separately from lots; link burial records to the precise place where possible. This increases data-model complexity but avoids ambiguous assignment.'],
['Spatial accuracy','Use imported mapped lots/pathways and device GPS only during navigation. Guidance is approximate and depends on map alignment, mapped paths, permissions, and signal quality.'],
['Maintainability','Use a Flutter/Supabase client-server boundary and Edge Functions for privileged tasks. This is simpler than maintaining a custom server but creates a managed-platform dependency.'],
])
heading(doc,'1.5 Table of Components',2)
table(doc,['Component','Purpose','Technology'],[
['Flutter web client','Role-specific screens, forms, maps, reports, and responsive UI.','Flutter, Dart, Material UI'],
['Navigation and state','Route guards and role portal selection; state providers.','go_router, Riverpod'],
['Map and location','Lot/grave map layers, routing context, location permissions.','flutter_map, OpenStreetMap tiles, Geolocator'],
['Authentication','Email/password session and role-based access.','Supabase Auth, JWT'],
['Operational data','Lots, graves, burials, informants, ownership, payments, logs.','Supabase PostgreSQL, PostgREST'],
['Secure operations','Public registration and admin user-management actions.','Supabase Edge Functions, TypeScript'],
['File storage','Receipt attachment references used by payment requests.','Supabase Storage'],
['Live refresh','Refreshes reports and admin monitoring after data changes.','Supabase Realtime'],
['Hosting','Serves the compiled Flutter web application over HTTPS.','Vercel'],
], [1.35,2.8,2.3])
heading(doc,'1.6 Design Decisions',2)
table(doc,['Decision','Reason'],[
['Role-based portal routing','Separates administrator, visitor, lot-owner, and gate-officer tasks and prevents users from entering an unauthorized portal.'],
['Supabase as integrated backend','Provides managed authentication, database access, file storage, realtime events, and edge execution without separate custom servers.'],
['Map lots and individual graves','A lot can contain multiple grave slots, so a selected map lot can identify the specific grave or apartment crypt face.'],
['GIS import boundary','Map polygons and new spatial geometry are maintained through QGIS/import processes instead of unrestricted in-app polygon creation.'],
['Paginated server-side lists','User and informant data are loaded in pages to reduce browser CPU and avoid loading thousands of rows at once.'],
['Receipt-review payments','Lot owners submit a receipt and an administrator approves or rejects it, maintaining an accountable single-payment flow.'],
])
heading(doc,'Supporting architectural scenarios',3)
table(doc,['View','What it shows in GeoGrave'],[
['Logical','Four roles use a shared operational model: accounts, lots, graves, burial records, informants, ownerships, payments, visitor logs, reports, and audit records.'],
['Process','A visitor searches or scans a grave, the client retrieves matching operational data, and a check-in/log record is written. A payment request follows owner upload, admin review, and transaction recording.'],
['Development','The Flutter application is organized by screens, services, utilities, widgets, providers, and tests. Supabase functions isolate elevated account operations.'],
['Physical','A browser loads the Flutter web bundle from Vercel and connects over HTTPS to the hosted Supabase project.'],
['Scenarios','Role sign-in, visitor grave finding, crypt-face assignment, lot purchase/payment review, user management, reporting, and gate check-in tie the views together.'],
])
heading(doc,'Design trade-off rationale',3)
table(doc,['Quality attribute','Decision and trade-off'],[
['Security and privacy','Use managed Auth, role routing, database constraints, protected Edge Functions, and audit records. This relies on correct Supabase policy/function configuration and secure environment administration.'],
['Usability','Use dedicated portals and shared UI patterns for each role. Role-specific navigation reduces cognitive load but requires route and sidebar tests for each screen size.'],
['Performance','Use pagination, deferred route loading, cached map layers, and server-side filtered queries. These reduce startup/browser cost but require careful cache invalidation.'],
['Data correctness','Model individual graves and crypt faces separately from lots; link burial records to the precise place where possible. This increases data-model complexity but avoids ambiguous assignment.'],
['Spatial accuracy','Use imported mapped lots/pathways and device GPS only during navigation. Guidance is approximate and depends on map alignment, mapped paths, permissions, and signal quality.'],
['Maintainability','Use a Flutter/Supabase client-server boundary and Edge Functions for privileged tasks. This is simpler than maintaining a custom server but creates a managed-platform dependency.'],
])
heading(doc,'1.7 Design Patterns in the Code',2)
table(doc,['Pattern','Use in GeoGrave'],[
['Provider/state management','Riverpod providers expose authenticated Supabase client and state changes to the widget tree.'],
['Facade/service layer','Services such as visitor map data, GPS tracking, audit logging, and admin ownership isolate backend/map details from screens.'],
['Strategy through role mapping','Role normalization and role-to-home mapping select a portal while keeping route-guard logic centralized.'],
['Observer/event subscription','Supabase Realtime subscriptions refresh operational analytics after monitored tables change.'],
['Adapter','Map/lot formatting and geometry utilities convert database fields and GeoJSON-like data into UI-ready representations.'],
['Algorithmic services','DBSCAN groups spatial burial locations for hotspot analysis; route utilities provide shortest-path navigation across mapped path nodes and edges.'],
])

doc.add_page_break()
heading(doc,'PART II. SYSTEM INTEGRATION',1)
heading(doc,'2.1 Integration Approach',2)
para(doc,'GeoGrave uses API-based integration between the Flutter application and managed Supabase services. Structured JSON calls are used for account and operational data; edge functions are used where privileged server-side action is required; Storage holds receipt references; Realtime communicates database changes; and imported GIS data supplies the geometry used by the map. A message broker was not adopted because the client and managed platform services do not need a separate enterprise bus for the documented workflows.')
heading(doc,'2.2 Integration Diagram',2); doc.add_picture(str(INTEGRATION),width=Inches(6.25)); doc.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
para(doc,'Figure 2. GeoGrave integration flow: client requests, managed service calls, data storage, and change notifications.')
heading(doc,'2.3 Integration Points',2)
table(doc,['Connected components','Method','Data format','Purpose'],[
['Flutter client ↔ Supabase Auth','Supabase Flutter SDK over HTTPS','JWT, JSON','Register, sign in, recover password, establish session.'],
['Flutter client ↔ PostgreSQL','PostgREST via Supabase SDK','JSON','Create/read/update operational records under row-level policy rules.'],
['Flutter client ↔ Edge Functions','HTTPS function invocation','JSON','Run public registration and administrator-only user management.'],
['Flutter client ↔ Storage','Supabase Storage SDK','Binary file and URL','Attach and retrieve payment receipt references.'],
['Flutter client ↔ Realtime','WebSocket subscriptions','Postgres change events','Refresh reports and monitoring after operational changes.'],
['Flutter client ↔ map/location services','HTTPS map tiles and device/browser permission APIs','Raster tiles, coordinates','Render cemetery geography and show location-aware routing.'],
['QGIS/import data ↔ cemetery map','Controlled import and mapped feature data','GeoJSON, coordinates, attributes','Bring verified lots, blocks, pathways, map features, and labels into the operational map.'],
['Vercel ↔ Flutter build output','Static deployment over HTTPS','HTML, JS, assets','Host the web client and route single-page application paths to index.html.'],
], [1.55,1.25,1.3,2.35])
heading(doc,'2.4 Service Contract and API Design',2)
table(doc,['Operation','Caller and contract','Validation/result'],[
['Public registration','Unauthenticated Flutter client calls public-register with JSON fullName, email, password, and role.','Function validates required values and returns an account/profile outcome without exposing service credentials.'],
['Admin user management','Administrator calls admin-user-management with list, create, update, or recover_profile action JSON.','Function verifies an administrator profile before using privileged Auth administration.'],
['Operational CRUD','Authenticated Flutter client uses Supabase SDK table operations for cemetery lots, burials, informants, ownerships, requests, and logs.','Database keys/relationships and policies constrain allowed operations.'],
['Payment receipt','Lot owner submits a request containing ownership reference, amount, date, notes, and receipt URL/path.','Administrator approves/rejects; approval creates transaction history and completes the ownership payment state.'],
['Realtime reports','Admin analytics subscribes to monitored table changes.','Postgres change event requests a refreshed report dataset after a short debounce.'],
])
heading(doc,'2.5 Middleware and Event Patterns',2)
table(doc,['Pattern','Use in GeoGrave'],[
['Route guard','GoRouter inspects authenticated session and resolved role before allowing a portal route.'],
['Client SDK abstraction','Supabase Flutter SDK provides Auth, PostgREST, Storage, function invocation, and Realtime access through one client.'],
['Realtime observer','A report-monitoring channel observes changes to operational tables and debounces refreshes.'],
['Edge-function authorization boundary','The admin-user-management function verifies admin context before performing service-level account operations.'],
])
heading(doc,'2.6 Integration Challenges Addressed',2)
para(doc,'The project faced the practical challenge of reconciling imported cemetery data with current Auth accounts, spatial mapping, account roles, payment-review flow, and map status. The integration design keeps imported public profiles available without creating duplicate portal identities, keeps QGIS as the controlled source for new geometry, and uses exact grave/crypt selection for burial assignment.')
heading(doc,'2.7 Integration Problems Met and Solutions',2)
table(doc,['Problem','Resolution'],[
['Public profiles and Auth accounts can differ','Admin user-management function merges directory profiles with Auth-only identities and paginates the combined result.'],
['Large user/informant lists cause slow UI','Pagination is used; informant search is submitted to the database before the page is fetched.'],
['Crypt-grid action opened a separate editor','The selected crypt face is now passed into the existing Burial Records add workflow.'],
['Payment workflow implied installments','The receipt-review workflow was simplified to a single approved payment and reflected in owner and admin screens.'],
['Map status could be stale','The visitor map uses an effective status that prioritizes a linked burial when determining occupancy.'],
['GPS may be denied or imprecise','The visitor flow retains an entrance-based route preview and provides a retryable location-permission state instead of claiming an exact visitor position.'],
['Spatial results depend on mapped data quality','Hotspot analysis excludes records with missing geography and documents that DBSCAN clusters are exploratory operational indicators, not significance tests.'],
])

doc.add_page_break()
heading(doc,'PART III. SYSTEM TESTING',1)
heading(doc,'3.1 Test Plan',2)
para(doc,'The test environment is Flutter web/widget test tooling with the project test suite, the Supabase production project for integration behavior, and the Vercel-hosted web application for deployment checks. Unit tests cover domain utilities such as crypt labels, route roles, map geometry, pagination helpers, analytics, and status rules. Widget tests cover navigation, forms, login error treatment, keyboard behavior, map interaction, logout reachability, and responsive layouts. Integration/system checks validate Supabase authentication, role routing, CRUD workflows, Edge Functions, storage-backed receipt flow, realtime report refresh, and the production HTTPS route.')
heading(doc,'3.2 Integration Point Coverage',2)
table(doc,['Integration point','Coverage method','Evidence to retain'],[
['Auth and role routing','Widget/system sign-in and route guard tests for all supported roles.','Test output, login screenshot, role portal screenshots.'],
['Supabase database','Manual CRUD walkthrough for lots, burials, informants, ownership, and visitor logs.','Synthetic test-record screenshots and audit/log evidence.'],
['Edge Functions','Function invocation through registration and user-management screens.','Function deployment dashboard and successful action result.'],
['Storage and payments','Owner upload and admin review with a synthetic receipt.','Receipt request/review screenshots; generated transaction row.'],
['Map and GPS','Widget tests plus browser permission walkthrough.','Map search/selected-lot screenshot and permission outcome.'],
['QGIS map import','Controlled import validation and administrator map review.','Imported lot/pathway count, selected feature, and map screenshot.'],
['Vercel deployment','HTTPS and deep-link checks against production URL.','Browser address bar/live route screenshot and HTTP check.'],
])
landscape = doc.add_section(WD_SECTION_START.NEW_PAGE)
landscape.orientation = WD_ORIENT.LANDSCAPE
landscape.page_width=Inches(11.69); landscape.page_height=Inches(8.27)
landscape.top_margin=landscape.bottom_margin=Inches(.55); landscape.left_margin=landscape.right_margin=Inches(.45)
page_number(landscape)
heading(doc,'3.3 System Test Log Sheet',2)
tests=[
['TC-01','Authentication','System','Valid login','Sign in as each supported role','Valid email/password','Session starts and role portal opens','PASSED','Automated and manual route checks','Retest after release'],
['TC-02','Authentication','System','Invalid login','Enter invalid credentials','Bad credentials','Actionable error without raw backend details','PASSED','Covered by sign-in error tests',''],
['TC-03','Registration','Integration','Public registration','Submit valid public account','Name, email, password','Edge Function creates Auth and profile records','PASSED','public-register function deployed',''],
['TC-04','User management','Integration','Combined identity listing','Open page 2 and filter a role','Role filter, page 2','All matching public/Auth users paginate','PASSED','Server-side combined query and filter',''],
['TC-05','Lot management','System','Update lot information','Edit class, block, lot label, price','Valid lot data','Lot data saves and map label updates','MANUAL CHECK','Verify with admin account','Capture screenshot'],
['TC-06','Apartment crypt','Unit','Crypt slot label','Build/parse crypt slot','Known slot code','Stable crypt face label','PASSED','apartment_crypt_test',''],
['TC-07','Burial records','System','Create linked burial','Assign burial to selected lot/crypt','Valid deceased and slot','Burial links to exact lot or face','MANUAL CHECK','Verify in production','Capture screenshot'],
['TC-08','Informants','Integration','Server search before pagination','Search informant then page results','Known keyword','Matching rows are counted and paginated server-side','PASSED','Submitted keyword query',''],
['TC-09','Payments','Integration','Receipt review','Owner submits receipt; admin approves','Receipt and amount','Request status updates and transaction is recorded','MANUAL CHECK','Verify receipt storage/policy','Capture screenshot'],
['TC-10','Visitor map','System','Find available lot','Tap available lot','Available lot','Map detail shows inquiry action','PASSED','Effective availability status used',''],
['TC-11','Visitor map','Widget','Missing walking path','Start route with missing path','No route map data','Explicit no-route message','FAILED','Current test expectation does not match rendered UI','Fix message/widget then retest'],
['TC-12','Visitor navigation','Widget','GPS denied/weak','Open navigation without usable location','Denied or low-accuracy location','Entrance fallback and retry option','PASSED','Covered by visitor start-route tests',''],
['TC-13','Visitor portal','Widget','Logout at desktop width','Open sidebar at 1280x900','Visitor session','Logout remains reachable','FAILED','Finder fails after current layout change','Adjust test/layout and retest'],
['TC-14','Analytics','Unit','DBSCAN burial hotspots','Cluster mapped burial coordinates','Mapped and isolated points','Clusters/noise calculated; missing geography excluded','PASSED','cemetery_analytics_test',''],
['TC-15','Analytics','Unit','Monthly lot sales','Aggregate ownership start dates','Ownership records','Monthly totals exclude cancelled/rejected sales','PASSED','Analytics logic covered by report review',''],
['TC-16','Reports','Integration','Realtime refresh','Change monitored record','Database update','Reports reload after event','MANUAL CHECK','Verify with admin session',''],
['TC-17','Security','System','Unauthorized portal','Navigate to restricted route','Visitor session to /admin','Router redirects to permitted portal','PASSED','Role app and router tests',''],
]
table(doc,['Test Case ID','Module','Type','Scenario','Test Case','Input','Expected Output','Status','Solution','Remarks'],tests,[.5,.6,.55,.75,.95,.65,1.0,.55,.8,.65])
portrait = doc.add_section(WD_SECTION_START.NEW_PAGE)
portrait.orientation = WD_ORIENT.PORTRAIT
portrait.page_width=Inches(8.27); portrait.page_height=Inches(11.69)
portrait.top_margin=portrait.bottom_margin=portrait.left_margin=portrait.right_margin=Inches(1)
page_number(portrait)
heading(doc,'3.4 Test Summary',2)
para(doc,'The Flutter test run on 5 December 2026 recorded 90 passing checks and 5 failing checks. The failures are widget-test expectations around visitor logout placement and visitor-route messaging, not unhandled test-run crashes. These cases remain documented as failed until the UI/test expectations are aligned and the suite is rerun. Manual production checks remain necessary for database policies, upload behavior, realtime propagation, QGIS import verification, GPS route quality, and full role workflows.')
table(doc,['Test type','Status at documented run','Interpretation'],[
['Unit and utility tests','Passing coverage included crypt slots, roles, map geometry, analytics, batch labels, GPS and logout services.','Core pure logic is exercised in isolation.'],
['Widget tests','Most passing; five failures reported by the full suite.','Failures must be fixed/retested before final sign-off.'],
['Integration/system checks','Structured manual checks listed in the log.','Requires capture with synthetic records/accounts; do not claim passed until completed.'],
])
heading(doc,'Test Log Sign-off',3)
signoff = doc.add_table(rows=3, cols=3); signoff.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, role in enumerate(['Prepared by\nSystem Analyst','Conducted by\nProgrammer/QA Tester','Validated by\nIT411 Instructor']):
    set_cell(signoff.rows[0].cells[i], '\n\n\n____________________________\n'+role)
for cell in signoff.rows[0].cells: cell.width=Inches(2.15)
doc.add_paragraph()

doc.add_page_break()
heading(doc,'PART IV. DEPLOYMENT',1)
heading(doc,'4.1 Deployment Status',2)
para(doc,'The production web application is hosted on Vercel at https://geograve-ph.vercel.app. The static Flutter web build is deployed to Vercel and configured with a single-page application rewrite to index.html. The backend is a hosted Supabase project used by the deployed client. QGIS remains an external preparation tool for new map polygons and spatial-data updates before controlled import into GeoGrave.')
heading(doc,'4.2 Security Measures',2)
table(doc,['Measure','Implementation'],[
['Transport security','Vercel serves the production application over HTTPS; Supabase SDK and Edge Function calls use HTTPS.'],
['Authentication and authorization','Supabase Auth issues sessions. GoRouter checks session state and routes users only to role-appropriate portals.'],
['Server-side privileged operations','Admin account actions use a secured Edge Function that verifies administrator access before using service capabilities.'],
['Input validation','Forms validate required data; Edge Functions normalize roles and validate required user fields and password length.'],
['Database constraints','Foreign keys, unique keys, and relationship tables protect record integrity; delete flows check linked burial records.'],
['Location privacy','GPS access is permission-based and is used for active visitor navigation; route guidance falls back to the entrance when a usable location is unavailable.'],
['Auditability','Audit-log records capture operational actions, affected entities, and actor context.'],
])
heading(doc,'4.3 Operational Readiness and Known Limits',2)
table(doc,['Area','Current readiness or limit'],[
['Operational use','Role-based portals, record management, map display, reports, and hosted access are available through the deployed application.'],
['Spatial maintenance','New lots/polygons remain dependent on verified QGIS/import preparation; operational users should not fabricate geometry in the app.'],
['GPS and navigation','Guidance is approximate and limited to mapped paths and device permission/signal. Entrance fallback is used where a usable position is unavailable.'],
['Payments','The implemented workflow is receipt submission and administrator approval. It is not a payment-gateway or automatic financial settlement integration.'],
['Testing limit','The documented full test run has five remaining widget-test failures that require correction/retest before final sign-off.'],
])
heading(doc,'APPENDIX A. TEST ACCOUNTS',1)
para(doc,'Do not include real passwords in the printed or uploaded report. Provide the instructor separately with approved non-production test credentials, then complete this table before submission.')
table(doc,['Role','Test email','Purpose'],[['Administrator','[admin test email]','Manage records, maps, users, reports, payment review.'],['Visitor','[visitor test email]','Search graves, use map, log visit.'],['Lot owner','[owner test email]','View assigned lot and submit receipt request.'],['Gate officer','[gate test email]','Use QR/manual check-in workflow.']],[1.3,2.5,3.35])
heading(doc,'APPENDIX B. SCREENSHOTS OF KEY SCREENS',1)
for item in ['Administrator dashboard and reports','User management with paginated role filter','Burial record form and crypt-face preselection','Visitor map, lot details, GPS permission state, and inquiry action','Lot-owner dashboard and receipt submission','Gate-officer check-in/QR workflow','Hotspot map with density legend and visitor calendar','QGIS-prepared map or controlled import evidence','Vercel live URL in browser and Supabase dashboard or function deployment']:
    bullet(doc,'[Insert screenshot] '+item)
heading(doc,'APPENDIX C. TEST EVIDENCE AND HOW TO REPEAT IT',1)
para(doc,'Use only synthetic accounts and non-production test records when collecting evidence. Do not store passwords in this document or in the repository. Before final submission, replace all bracketed title-page values, complete manual rows in the test log, insert screenshots, and rerun the full automated suite after each correction.')
table(doc,['Step','Command or action','Expected evidence'],[
['1','flutter test --reporter compact','A saved console log showing total passing/failing checks.'],
['2','flutter analyze','No unresolved analyzer errors for changed production files.'],
['3','Open https://geograve-ph.vercel.app','HTTPS loads and known deep links open the Flutter single-page app.'],
['4','Sign in with each synthetic role','Correct home portal and restricted route behavior.'],
['5','Run the manual log rows','Screenshots and audit rows for CRUD, payment, map, and reporting flows.'],
['6','Export final PDF','A4 layout, page numbers, complete test log, signature lines, screenshots, and correct LMS filename.'],
])

doc.save(DOCX)
print(DOCX)
