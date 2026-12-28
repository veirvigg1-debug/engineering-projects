function Project2040Final
% EGR 101 creative project starter. Personalize and test before submission.
bg=[.96 .97 .99]; fg=[.08 .16 .27]; blue=[.08 .29 .55]; panel=[.88 .92 .96];
f=uifigure('Name','PROJECT 2040 | A journey through engineering','Position',[40 50 1320 790],'Color',bg);
g=uigridlayout(f,[5 2]); g.RowHeight={48,32,48,'1x',52}; g.ColumnWidth={'3x','2x'}; g.BackgroundColor=bg; g.Padding=[22 18 22 18]; g.RowSpacing=12; g.ColumnSpacing=18;
h=uilabel(g,'Text','Project 2040','FontName','Segoe UI','FontSize',30,'FontWeight','bold','FontColor',blue); h.Layout.Row=1; h.Layout.Column=[1 2];
sub=uilabel(g,'Text','A PERSONAL JOURNEY THROUGH CHEMICAL ENGINEERING   /   EGR 101','FontName','Segoe UI','FontSize',13,'FontColor',[.28 .38 .50]); sub.Layout.Row=2; sub.Layout.Column=[1 2];
years={'2026 | Origin','2027 | Foundations','2028 | Innovation','2029 | Industry','2034 | Leadership','2039–40 | Future'};
d=uidropdown(g,'Items',years,'Value',years{1},'Visible','off'); d.Layout.Row=2; d.Layout.Column=2;
nav=uigridlayout(g,[1 6]); nav.Layout.Row=3; nav.Layout.Column=[1 2]; nav.Padding=[0 0 0 0]; nav.BackgroundColor=bg; nav.ColumnWidth=repmat({'1x'},1,6);
buttons=gobjects(1,6); for ii=1:6, buttons(ii)=uibutton(nav,'Text',years{ii},'FontName','Segoe UI','FontSize',12,'ButtonPushedFcn',@(~,~)jump(ii)); end
a=uiaxes(g); a.Layout.Row=4; a.Layout.Column=1; a.Color=bg; a.XColor=fg; a.YColor=fg; a.ZColor=fg;
side=uigridlayout(g,[5 1]); side.Layout.Row=4; side.Layout.Column=2; side.BackgroundColor=panel; side.Padding=[20 18 20 18]; side.RowHeight={24,65,24,'1x',24};
chapter=uilabel(side,'FontColor',blue,'FontSize',12,'FontWeight','bold');
heading=uilabel(side,'FontName','Segoe UI','FontSize',27,'FontWeight','bold','FontColor',fg,'WordWrap','on');
uilabel(side,'Text','THE STORY  /  PERSONAL REFLECTION','FontSize',11,'FontColor',blue,'FontWeight','bold');
p=uitextarea(side,'Editable','off','FontName','Segoe UI','FontSize',15,'BackgroundColor',panel,'FontColor',fg);
uilabel(side,'Text','MY FUTURE  /  LEARN. DESIGN. LEAD.','FontSize',11,'FontColor',blue);
controls=uigridlayout(g,[1 5]); controls.Layout.Row=5; controls.Layout.Column=[1 2]; controls.Padding=[0 0 0 0]; controls.BackgroundColor=bg;
labels={'Previous chapter','Rotate scene','Reset camera','Next chapter','Export 3D models'}; callbacks={@(~,~)step(-1),@spin,@(~,~)view(a,[38 32]),@next,@exportModels};
for ii=1:5, uibutton(controls,'Text',labels{ii},'FontName','Segoe UI','FontSize',14,'BackgroundColor',panel,'FontColor',fg,'ButtonPushedFcn',callbacks{ii}); end
stories={...
{'ORIGIN | Why engineering','My interest in engineering began with solving technical problems and understanding how systems work. College has helped me see engineering as more than invention: it requires teamwork, communication, safety and disciplined analysis. Exploring different majors in EGR 101 helped me focus on chemical engineering because it connects chemistry, mathematics and large-scale systems.','My first semester shifted my focus from exploring engineering disciplines to designing and improving chemical processes. I want to connect scientific discovery with practical industrial solutions.'},...
{'FOUNDATIONS | Becoming a successful student','Chemical engineering excites me because molecular behavior can be translated into useful industrial processes. Calculus and chemistry build the foundation for material balances, thermodynamics and transport. In EGR 102, MATLAB helped me learn to break problems into computational steps. In EGR 101, exploring majors and engineering ethics helped me connect technical decisions with responsibility.','My strategy is to practice consistently, use office hours, study collaboratively, learn from mistakes and seek feedback. Curiosity, persistence, organization and integrity matter as much as grades.'},...
{'INNOVATION | Learning by doing','My undergraduate research and ChemE Car work connect theory to experiments. Exploring heat generation using calcium oxide and vinegar for a thermoelectric concept taught me to consider energy transfer, measurement and design constraints. I want to strengthen experimental design and data analysis.','I plan to pursue internships in process engineering, manufacturing or R&D. These are alternative pathways toward understanding industrial problems. Research and internships can complement each other.'},...
{'INDUSTRY | Graduation goal','I aim to begin as a process or manufacturing engineer, with R&D as another possible pathway. I want to improve efficiency, quality and reliability while protecting workers and the environment.','A successful engineer uses evidence, communicates uncertainty, respects safety requirements and takes responsibility for decisions. I will seek mentorship and learn how real plants operate.'},...
{'LEADERSHIP | Five years after graduation','I hope to lead process improvement projects and develop expertise in scale-up, project management and economic analysis. I want to mentor younger engineers and collaborate across disciplines.','Success means measurable improvements without sacrificing safety or ethics. I will build leadership through responsibility, feedback and continued technical learning.'},...
{'FOUNDER | Ten years after graduation','My long-term ambition is technical leadership or founding an engineering company. I want to develop scalable solutions to industrial problems and create meaningful employment.','I will evaluate market needs, technical feasibility, environmental impact and financial risk before expanding. This is an ambition, not a guaranteed outcome. A successful career combines innovation, responsibility and lasting value.'}};
d.ValueChangedFcn=@(~,~)render(); render();
function jump(k)
 d.Value=years{k}; render();
end
function step(delta)
 k=find(strcmp(d.Value,years)); jump(mod(k-1+delta,6)+1);
end
function next(~,~)
 k=find(strcmp(d.Value,years)); d.Value=years{mod(k,6)+1}; render();
end
function spin(~,~)
 [az,el]=view(a); for j=1:72, if ~isvalid(f),return,end; view(a,az+5*j,el); drawnow; pause(.025); end
end
function render()
 k=find(strcmp(d.Value,years)); chapter.Text=sprintf('CHAPTER %02d  /  %s',k,upper(years{k})); heading.Text=stories{k}{1}; p.Value=[stories{k}(2) {''} stories{k}(3:end)];
 for jj=1:6, buttons(jj).BackgroundColor=panel; buttons(jj).FontColor=fg; end; buttons(k).BackgroundColor=blue; buttons(k).FontColor=[1 1 1];
 cla(a); a.SortMethod='depth'; a.Projection='orthographic'; hold(a,'on');
 steel=[.57 .68 .76]; glass=[.16 .52 .78]; gold=[.94 .66 .22]; green=[.19 .48 .32]; white=[.82 .86 .9];
 % Thin floor below all geometry to prevent overlap.
 block(-.5,-.5,-.22,13,11,.18,[.78 .82 .86]);
 % Layered display plinth and inset paving.
 block(-.7,-.7,-.40,13.4,11.4,.16,[.55 .62 .69]);
 for xx=0:12, plot3(a,[xx xx],[0 10],[.012 .012],'Color',[.72 .77 .82]); end
 for yy=0:10, plot3(a,[0 12],[yy yy],[.012 .012],'Color',[.72 .77 .82]); end
 switch k
 case 1
 % Campus: masonry, glazed windows, columns, steps, landscaping.
 block(2,3,0,8,5,4,[.55 .34 .27]); block(1.8,2.8,4,8.4,5.4,.25,white);
 for floor=1:3
 for j=1:7
 block(2.35+j*.95,2.94,.3+floor*.95,.58,.08,.65,glass);
 block(2.3+j*.95,2.85,.25+floor*.95,.68,.15,.08,white);
 end
 end
 block(5.3,2.7,0,1.4,.3,1.65,[.09 .16 .23]);
 for j=1:4,tank(4+j*.8,2.3,0,.12,2.7,white);end
 block(4,1.95,2.7,4,.8,.2,white);
 for j=1:4,block(4.7-j*.12,2-j*.25,0,2.6+j*.24,.3,.5-j*.1,steel);end
 block(5.2,0,0,1.6,2,.035,[.55 .58 .62]);
 for x=[1 11],for y=[1.5 5 8.5],tree(x,y);end,end
 text(a,6,2.72,3.65,'UNIVERSITY OF KENTUCKY','Color',white,'FontWeight','bold','HorizontalAlignment','center','FontSize',9);
 % Side windows, roof details and campus landscaping.
 for yy=3.5:1:7.5, for zz=1:1:3, block(10,yy,zz,.05,.62,.65,glass); end,end
 block(3,4,4.25,6,3,.18,[.23 .29 .34]);
 for xx=[3 8], block(xx,5,4.43,1,1,.4,steel); end
 for xx=[3.3 8.7], block(xx,.8,0,.9,.6,.12,green); end
 case 2
 % Open laboratory with benches, glassware, hood and instrumentation.
 block(0,9,0,12,.2,4,[.38 .48 .58]); block(0,0,0,.2,9,2.5,[.38 .48 .58]);
 for j=1:4,block(.7+j*2.5,8.85,2.1,1.8,.12,1.2,glass);end
 for y=[2 6]
 for x=[2 9],block(x,y,0,.3,1.4,1.35,steel);end
 block(1.5,y,1.35,8,1.5,.16,white);
 for j=1:4,flask(2+j*1.4,y+.65,1.51,[.15 .35+j*.12 .8-j*.12]);end
 block(8,y+.2,1.51,1,1,.65,[.22 .3 .4]);block(8.12,y+.17,1.75,.76,.05,.27,glass);
 end
 block(9.7,7,0,2,2,1.4,steel);block(9.7,8.8,1.4,2,.2,2.3,steel);block(9.7,7,3.5,2,2,.3,steel);
 text(a,6,5,3.8,'CHEMISTRY / COMPUTATION','Color',fg,'HorizontalAlignment','center');
 % Cabinet doors and instrument displays.
 for xx=2:1.1:8, block(xx,2,.1,.95,.08,1.15,[.24 .36 .44]); block(xx+.65,1.91,.8,.16,.05,.05,gold); end
 for xx=[3 6], block(xx,6.4,1.52,.7,.5,.1,steel); block(xx,6.7,1.62,.7,.12,.65,[.12 .22 .32]); block(xx+.07,6.68,1.75,.56,.03,.4,glass); end
 case 3
 % Research workshop: vehicle, wheels, reactor and workbench.
 block(2,2,1,7,4,.3,steel);
 for x=[2.5 8.5],for y=[2.1 5.9],wheel(x,y,.8);end,end
 tank(4,4,1.3,.8,1.7,steel);tank(7,4,1.3,.65,1.2,glass);
 pipe([4 4 7 7],[4 4 4 4],[3 3.5 3.5 2.5],gold);
 for j=1:5,block(3+j*.65,2.5,1.3,.45,.8,.18,[.15 .25 .4]);end
 block(1,8,0,10,1.5,1.4,steel);for j=1:5,flask(1+j*1.7,8.6,1.4,glass);end
 text(a,5.5,4,4,'CHEME CAR / RESEARCH','Color',fg,'HorizontalAlignment','center');
 % Chassis rails and heat sink fins.
 for xx=3:.25:5, block(xx,3,1.5,.08,.8,.45,steel); end
 for yy=[2.3 5.5], block(2.2,yy,1.3,6.6,.12,.18,gold); end
 case 4
 % Process facility: storage, distillation, pipe racks and control room.
 for j=1:3
 x=2+(j-1)*3.6; vessel(x,2.3,0,.95,2.3,steel);
 vessel(x,6.7,0,.72,3.5+.5*(j==2),steel);
 pipe([x x x],[2.3 2.3 6.7],[2.3 3 3],gold);
 for z=[1 2 3],ring(x,6.7,z,.85,gold);end
 for z=.3:.35:3.5,plot3(a,[x+.8 x+1.1],[6.7 6.7],[z z],'Color',gold,'LineWidth',1);end
 if j<3,pipe([x x+3.6],[6.7 6.7],[3 3],gold);end
 end
 for x=[.8 5.6 10.8],block(x,4,0,.15,.15,2.8,steel);end
 pipe([.8 10.8],[4 4],[2.8 2.8],glass);
 % Pumps, support frames and safety railings.
 for xx=[2 5.6 9.2], block(xx-.5,3.5,0,1,.7,.15,steel); tank(xx,3.85,.15,.3,.55,glass); pipe([xx xx],[3.85 2.3],[.7 .7],steel); end
 for xx=.8:1.2:11.6, block(xx,9.7,0,.07,.07,.75,gold); end
 pipe([.8 11.6],[9.7 9.7],[.75 .75],gold);
 case 5
 % Leadership: open conference room, project review display and seating.
 block(0,9,0,12,.18,4,[.68 .75 .82]);
 block(0,0,0,.18,9,3,[.68 .75 .82]);
 for yy=1:2:7, block(.19,yy,1,.04,1.65,1.6,glass); end
 block(2,8.75,1.1,8,.15,2.3,[.10 .20 .32]);
 for j=1:6, block(2.5+j*.95,8.56,1.3,.55,.12,.25+j*.22,[.28 .67 .85]); end
 for xx=[3 9], for yy=[3 6], block(xx,yy,0,.18,.18,1.3,steel); end,end
 block(2.5,2.6,1.3,7,4,.22,[.52 .35 .23]);
 for xx=[3.3 5.5 7.7], for yy=[1.5 7.1]
 block(xx,yy,0,.12,.12,.65,steel); block(xx-.35,yy-.35,.65,.8,.8,.18,[.15 .25 .36]);
 block(xx-.35,yy-.38+(yy>4)*.75,.8,.8,.12,.75,[.15 .25 .36]);
 end,end
 for xx=[4 6 8],block(xx,4,1.53,.65,.45,.05,white);end
 text(a,6,8.4,3.7,'PROJECT REVIEW','Color',fg,'HorizontalAlignment','center','FontWeight','bold');
 case 6
 % Future company: office and pilot manufacturing facility.
 block(1,4,0,5,5,4.5,[.76 .81 .86]); block(.85,3.85,4.5,5.3,5.3,.2,steel);
 for zz=.65:1:3.65, for xx=1.4:.85:5.4, block(xx,3.94,zz,.6,.08,.68,glass);end,end
 for zz=.65:1:3.65, for yy=4.4:.85:8.4, block(6,yy,zz,.06,.6,.68,glass);end,end
 block(2.8,3.8,0,1.4,.2,1.4,[.12 .30 .48]);
 block(7,5,0,5,4,2.6,[.66 .72 .77]); block(6.9,4.9,2.6,5.2,4.2,.2,steel);
 for xx=[8 10],block(xx,4.92,.2,1.4,.08,1.7,[.26 .35 .44]);end
 for xx=[8 10.5],vessel(xx,2,0,.65,2,steel);end
 pipe([8 8 10.5 10.5],[2 2 2 2],[2 2.5 2.5 2],gold);
 for xx=[1 5.5],tree(xx,1.5);end
 text(a,3.5,3.7,4.9,'FUTURE ENGINEERING COMPANY','Color',fg,'HorizontalAlignment','center','FontWeight','bold','FontSize',9);
 end
 axis(a,[-1 13 -1 11 -.6 6]); daspect(a,[1 1 1]); view(a,[38 32]); axis(a,'off');
 title(a,'','Color',fg); camlight(a,'headlight'); camlight(a,-55,35); lighting(a,'gouraud'); material(a,'dull'); hold(a,'off');
end
function exportModels(~,~)
 old=d.Value;
 [name,folder]=uiputfile('*.png','Export actual MATLAB models','Project2040_MATLAB_Objects.png');
 if isequal(name,0),return,end
 out=figure('Visible','off','Color','w','Position',[100 100 1800 1100],'Renderer','opengl');
 cleanup=onCleanup(@()finishExport(out,old));
 layout=tiledlayout(out,2,3,'Padding','compact','TileSpacing','compact');
 names={'2026 | University','2027 | Laboratory','2028 | ChemE Car','2029 | Process plant','2034 | Leadership','2039–40 | Future company'};
 for q=1:6
  d.Value=years{q}; render(); drawnow;
  ax=nexttile(layout); hold(ax,'on'); ax.SortMethod='depth'; ax.Projection='orthographic';
  objs=a.Children; objs=objs(~strcmp(getTypeList(objs),'light'));
  for n=numel(objs):-1:1, copyobj(objs(n),ax); end
  axis(ax,[-1 13 -1 11 -.6 6]); daspect(ax,[1 1 1]); view(ax,[38 32]); axis(ax,'off');
  camlight(ax,'headlight'); camlight(ax,-55,35); lighting(ax,'gouraud'); material(ax,'dull');
  title(ax,sprintf('%02d  %s',q,names{q}),'FontSize',18,'Color',[.05 .19 .36]);
 end
 drawnow; exportgraphics(layout,fullfile(folder,name),'Resolution',180,'BackgroundColor','white');
 uialert(f,'Actual MATLAB geometry exported successfully.','Export complete','Icon','success');
end
function types=getTypeList(objs)
 types=cell(numel(objs),1);
 for n=1:numel(objs),types{n}=objs(n).Type;end
end
function finishExport(out,old)
 if isgraphics(out),close(out);end
 if isvalid(f),d.Value=old;render();end
end
function block(x,y,z,w,l,h,c)
 v=[0 0 0;w 0 0;w l 0;0 l 0;0 0 h;w 0 h;w l h;0 l h]+[x y z]; faces=[4 3 2 1;5 6 7 8;1 2 6 5;2 3 7 6;3 4 8 7;4 1 5 8]; patch(a,'Vertices',v,'Faces',faces,'FaceColor',c,'EdgeColor','none','FaceLighting','flat');
end
function tank(x,y,z,r,h,c)
 [xx,yy,zz]=cylinder(r,48); surf(a,xx+x,yy+y,zz*h+z,'FaceColor',c,'EdgeColor','none','FaceLighting','gouraud'); t=linspace(0,2*pi,49); fill3(a,x+r*cos(t),y+r*sin(t),ones(size(t))*(z+h),c,'EdgeColor','none');
end
function vessel(x,y,z,r,h,c)
 tank(x,y,z,r,h,c); [xx,yy,zz]=sphere(32); zz=max(zz,0); surf(a,x+r*xx,y+r*yy,z+h+.45*r*zz,'FaceColor',c,'EdgeColor','none');
end
function tree(x,y)
 tank(x,y,0,.12,.8,[.37 .23 .15]); [xx,yy,zz]=sphere(24); surf(a,x+.65*xx,y+.65*yy,1.3+.85*zz,'FaceColor',[.19 .48 .32],'EdgeColor','none');
end
function flask(x,y,z,c)
 [xx,yy,zz]=cylinder([.27 .29 .12 .09 .09],32); surf(a,x+xx,y+yy,z+zz*.8,'FaceColor',c,'FaceAlpha',1,'EdgeColor','none');
end
function wheel(x,y,z)
 [xx,yy,zz]=cylinder(.72,40); surf(a,x+xx,y+.45*zz-.225,z+yy,'FaceColor',[.08 .09 .11],'EdgeColor','none'); t=linspace(0,2*pi,41); for side=[-.226 .226],fill3(a,x+.45*cos(t),y+side+zeros(size(t)),z+.45*sin(t),[.55 .62 .7],'EdgeColor','none');end
end
function pipe(x,y,z,c)
 plot3(a,x,y,z,'Color',c,'LineWidth',5);
end
function ring(x,y,z,r,c)
 t=linspace(0,2*pi,60);plot3(a,x+r*cos(t),y+r*sin(t),z+zeros(size(t)),'Color',c,'LineWidth',2);
end
end
