
from fastapi import APIRouter, Depends, HTTPException, status, Query, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List, Optional
import json

from ..database import get_db
from ..models.techinnovation import (
    InnovationLab, LabResource, InnovationProject, ProjectMilestone, 
    MilestoneTask, LabExperiment, IntellectualProperty, 
    InnovationChallenge, ChallengeSubmission
)
from ..schemas.techinnovation import *
from ..models.users import User

router = APIRouter()

# WebSocket connections manager للتعاون في الوقت الفعلي
class CollaborationManager:
    def __init__(self):
        self.active_connections: dict = {}

    async def connect(self, websocket: WebSocket, project_id: str):
        await websocket.accept()
        if project_id not in self.active_connections:
            self.active_connections[project_id] = []
        self.active_connections[project_id].append(websocket)

    def disconnect(self, websocket: WebSocket, project_id: str):
        if project_id in self.active_connections:
            self.active_connections[project_id].remove(websocket)
            if not self.active_connections[project_id]:
                del self.active_connections[project_id]

    async def broadcast(self, message: dict, project_id: str):
        if project_id in self.active_connections:
            for connection in self.active_connections[project_id]:
                try:
                    await connection.send_json(message)
                except:
                    pass

collaboration_manager = CollaborationManager()

# WebSocket endpoint للتعاون في الوقت الفعلي
@router.websocket("/ws/innovation/{project_id}")
async def websocket_endpoint(websocket: WebSocket, project_id: str):
    await collaboration_manager.connect(websocket, project_id)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # معالجة أنواع الرسائل المختلفة
            if message["type"] == "code_edit":
                await collaboration_manager.broadcast({
                    "type": "code_update",
                    "user": message["user"],
                    "changes": message["changes"],
                    "timestamp": message["timestamp"]
                }, project_id)
                
            elif message["type"] == "chat_message":
                await collaboration_manager.broadcast({
                    "type": "chat_message",
                    "user": message["user"],
                    "message": message["message"],
                    "timestamp": message["timestamp"]
                }, project_id)
                
            elif message["type"] == "cursor_move":
                await collaboration_manager.broadcast({
                    "type": "cursor_update",
                    "user": message["user"],
                    "position": message["position"],
                    "timestamp": message["timestamp"]
                }, project_id)

    except WebSocketDisconnect:
        collaboration_manager.disconnect(websocket, project_id)

# === نقاط نهاية المختبرات ===

@router.get("/labs", response_model=List[Lab])
async def get_labs(
    skip: int = 0,
    limit: int = 100,
    filter: LabFilter = Depends(),
    db: Session = Depends(get_db)
):
    """الحصول على قائمة المختبرات مع إمكانية التصفية"""
    query = db.query(InnovationLab)
    
    if filter.lab_type:
        query = query.filter(InnovationLab.lab_type == filter.lab_type)
    
    if filter.access_level:
        query = query.filter(InnovationLab.access_level == filter.access_level)
    
    if filter.min_capacity:
        query = query.filter(InnovationLab.capacity >= filter.min_capacity)
    
    if filter.max_capacity:
        query = query.filter(InnovationLab.capacity <= filter.max_capacity)
    
    if filter.search_query:
        query = query.filter(
            InnovationLab.name.ilike(f"%{filter.search_query}%") |
            InnovationLab.description.ilike(f"%{filter.search_query}%")
        )
    
    labs = query.offset(skip).limit(limit).all()
    return labs

@router.post("/labs", response_model=Lab)
async def create_lab(lab: LabCreate, db: Session = Depends(get_db)):
    """إنشاء مختبر ابتكار جديد"""
    db_lab = InnovationLab(**lab.dict())
    db.add(db_lab)
    db.commit()
    db.refresh(db_lab)
    return db_lab

@router.get("/labs/{lab_id}", response_model=LabWithResources)
async def get_lab(lab_id: int, db: Session = Depends(get_db)):
    """الحصول على تفاصيل مختبر معين"""
    lab = db.query(InnovationLab).filter(InnovationLab.id == lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="المختبر غير موجود")
    return lab

@router.put("/labs/{lab_id}", response_model=Lab)
async def update_lab(lab_id: int, lab_update: LabUpdate, db: Session = Depends(get_db)):
    """تحديث معلومات المختبر"""
    db_lab = db.query(InnovationLab).filter(InnovationLab.id == lab_id).first()
    if not db_lab:
        raise HTTPException(status_code=404, detail="المختبر غير موجود")
    
    update_data = lab_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_lab, field, value)
    
    db.commit()
    db.refresh(db_lab)
    return db_lab

@router.post("/labs/{lab_id}/join")
async def join_lab(lab_id: int, user_id: int, db: Session = Depends(get_db)):
    """انضمام مستخدم إلى مختبر"""
    lab = db.query(InnovationLab).filter(InnovationLab.id == lab_id).first()
    user = db.query(User).filter(User.id == user_id).first()
    
    if not lab or not user:
        raise HTTPException(status_code=404, detail="المختبر أو المستخدم غير موجود")
    
    if lab.current_usage >= lab.capacity:
        raise HTTPException(status_code=400, detail="المختبر ممتلئ")
    
    if user not in lab.users:
        lab.users.append(user)
        lab.current_usage += 1
        db.commit()
    
    return {"message": "تم الانضمام إلى المختبر بنجاح"}

# === نقاط نهاية الموارد ===

@router.get("/labs/{lab_id}/resources", response_model=List[LabResource])
async def get_lab_resources(lab_id: int, db: Session = Depends(get_db)):
    """الحصول على موارد المختبر"""
    resources = db.query(LabResource).filter(LabResource.lab_id == lab_id).all()
    return resources

@router.post("/labs/{lab_id}/resources", response_model=LabResource)
async def create_resource(lab_id: int, resource: LabResourceCreate, db: Session = Depends(get_db)):
    """إضافة مورد جديد إلى المختبر"""
    lab = db.query(InnovationLab).filter(InnovationLab.id == lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="المختبر غير موجود")
    
    db_resource = LabResource(**resource.dict())
    db.add(db_resource)
    db.commit()
    db.refresh(db_resource)
    return db_resource

# === نقاط نهاية المشاريع ===

@router.get("/projects", response_model=List[Project])
async def get_projects(
    skip: int = 0,
    limit: int = 100,
    filter: ProjectFilter = Depends(),
    db: Session = Depends(get_db)
):
    """الحصول على قائمة المشاريع مع إمكانية التصفية"""
    query = db.query(InnovationProject)
    
    if filter.category:
        query = query.filter(InnovationProject.category == filter.category)
    
    if filter.status:
        query = query.filter(InnovationProject.status == filter.status)
    
    if filter.stage:
        query = query.filter(InnovationProject.stage == filter.stage)
    
    if filter.min_budget:
        query = query.filter(InnovationProject.budget_required >= filter.min_budget)
    
    if filter.max_budget:
        query = query.filter(InnovationProject.budget_required <= filter.max_budget)
    
    if filter.technologies:
        # البحث في قائمة التقنيات (JSON array)
        for tech in filter.technologies:
            query = query.filter(InnovationProject.technologies.contains([tech]))
    
    if filter.search_query:
        query = query.filter(
            InnovationProject.name.ilike(f"%{filter.search_query}%") |
            InnovationProject.description.ilike(f"%{filter.search_query}%")
        )
    
    projects = query.offset(skip).limit(limit).all()
    return projects

@router.post("/projects", response_model=Project)
async def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """إنشاء مشروع ابتكار جديد"""
    db_project = InnovationProject(**project.dict())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@router.get("/projects/{project_id}", response_model=ProjectWithDetails)
async def get_project(project_id: int, db: Session = Depends(get_db)):
    """الحصول على تفاصيل مشروع معين"""
    project = db.query(InnovationProject).filter(InnovationProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="المشروع غير موجود")
    return project

@router.put("/projects/{project_id}", response_model=Project)
async def update_project(project_id: int, project_update: ProjectUpdate, db: Session = Depends(get_db)):
    """تحديث معلومات المشروع"""
    db_project = db.query(InnovationProject).filter(InnovationProject.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="المشروع غير موجود")
    
    update_data = project_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_project, field, value)
    
    db.commit()
    db.refresh(db_project)
    return db_project

@router.post("/projects/{project_id}/team")
async def add_team_member(project_id: int, user_id: int, role: str, db: Session = Depends(get_db)):
    """إضافة عضو إلى فريق المشروع"""
    project = db.query(InnovationProject).filter(InnovationProject.id == project_id).first()
    user = db.query(User).filter(User.id == user_id).first()
    
    if not project or not user:
        raise HTTPException(status_code=404, detail="المشروع أو المستخدم غير موجود")
    
    if user not in project.team_members:
        # استخدام العلاقة المباشرة بدلاً من الجدول الوسيط
        project.team_members.append(user)
        project.team_size = len(project.team_members)
        db.commit()
    
    return {"message": "تم إضافة العضو إلى الفريق بنجاح"}

# === نقاط نهاية المراحل ===

@router.get("/projects/{project_id}/milestones", response_model=List[Milestone])
async def get_project_milestones(project_id: int, db: Session = Depends(get_db)):
    """الحصول على مراحل المشروع"""
    milestones = db.query(ProjectMilestone).filter(ProjectMilestone.project_id == project_id).all()
    return milestones

@router.post("/projects/{project_id}/milestones", response_model=Milestone)
async def create_milestone(project_id: int, milestone: MilestoneCreate, db: Session = Depends(get_db)):
    """إضافة مرحلة جديدة إلى المشروع"""
    project = db.query(InnovationProject).filter(InnovationProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="المشروع غير موجود")
    
    db_milestone = ProjectMilestone(**milestone.dict())
    db.add(db_milestone)
    db.commit()
    db.refresh(db_milestone)
    
    # تحديث عدد مراحل المشروع
    project.milestone_count = db.query(ProjectMilestone).filter(
        ProjectMilestone.project_id == project_id
    ).count()
    db.commit()
    
    return db_milestone

# === نقاط نهاية المهام ===

@router.get("/milestones/{milestone_id}/tasks", response_model=List[Task])
async def get_milestone_tasks(milestone_id: int, db: Session = Depends(get_db)):
    """الحصول على مهام المرحلة"""
    tasks = db.query(MilestoneTask).filter(MilestoneTask.milestone_id == milestone_id).all()
    return tasks

@router.post("/milestones/{milestone_id}/tasks", response_model=Task)
async def create_task(milestone_id: int, task: TaskCreate, db: Session = Depends(get_db)):
    """إضافة مهمة جديدة إلى المرحلة"""
    milestone = db.query(ProjectMilestone).filter(ProjectMilestone.id == milestone_id).first()
    if not milestone:
        raise HTTPException(status_code=404, detail="المرحلة غير موجودة")
    
    db_task = MilestoneTask(**task.dict())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    
    # تحديث إحصائيات المرحلة
    milestone.tasks_total = db.query(MilestoneTask).filter(
        MilestoneTask.milestone_id == milestone_id
    ).count()
    db.commit()
    
    return db_task

# === نقاط نهاية التجارب ===

@router.post("/labs/{lab_id}/experiments", response_model=Experiment)
async def create_experiment(lab_id: int, experiment: ExperimentCreate, db: Session = Depends(get_db)):
    """بدء تجربة جديدة في المختبر"""
    lab = db.query(InnovationLab).filter(InnovationLab.id == lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="المختبر غير موجود")
    
    db_experiment = LabExperiment(**experiment.dict())
    db.add(db_experiment)
    db.commit()
    db.refresh(db_experiment)
    return db_experiment

@router.put("/experiments/{experiment_id}", response_model=Experiment)
async def update_experiment(experiment_id: int, experiment_update: ExperimentUpdate, db: Session = Depends(get_db)):
    """تحديث حالة التجربة أو نتائجها"""
    db_experiment = db.query(LabExperiment).filter(LabExperiment.id == experiment_id).first()
    if not db_experiment:
        raise HTTPException(status_code=404, detail="التجربة غير موجودة")
    
    update_data = experiment_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_experiment, field, value)
    
    db.commit()
    db.refresh(db_experiment)
    return db_experiment

# === نقاط نهاية الملكية الفكرية ===

@router.get("/projects/{project_id}/intellectual-properties", response_model=List[IntellectualProperty])
async def get_project_ip(project_id: int, db: Session = Depends(get_db)):
    """الحصول على الملكية الفكرية للمشروع"""
    ip_list = db.query(IntellectualProperty).filter(IntellectualProperty.project_id == project_id).all()
    return ip_list

@router.post("/projects/{project_id}/intellectual-properties", response_model=IntellectualProperty)
async def create_ip(project_id: int, ip: IntellectualPropertyCreate, db: Session = Depends(get_db)):
    """تسجيل ملكية فكرية جديدة"""
    project = db.query(InnovationProject).filter(InnovationProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="المشروع غير موجود")
    
    db_ip = IntellectualProperty(**ip.dict())
    db.add(db_ip)
    db.commit()
    db.refresh(db_ip)
    
    # تحديث حالة المشروع
    project.has_patent = True
    db.commit()
    
    return db_ip

# === نقاط نهاية التحديات ===

@router.get("/challenges", response_model=List[Challenge])
async def get_challenges(
    skip: int = 0,
    limit: int = 100,
    filter: ChallengeFilter = Depends(),
    db: Session = Depends(get_db)
):
    """الحصول على قائمة التحديات"""
    query = db.query(InnovationChallenge)
    
    if filter.category:
        query = query.filter(InnovationChallenge.category == filter.category)
    
    if filter.difficulty:
        query = query.filter(InnovationChallenge.difficulty == filter.difficulty)
    
    if filter.status:
        query = query.filter(InnovationChallenge.status == filter.status)
    
    if filter.min_prize:
        query = query.filter(InnovationChallenge.prize_amount >= filter.min_prize)
    
    if filter.max_prize:
        query = query.filter(InnovationChallenge.prize_amount <= filter.max_prize)
    
    if filter.search_query:
        query = query.filter(
            InnovationChallenge.title.ilike(f"%{filter.search_query}%") |
            InnovationChallenge.description.ilike(f"%{filter.search_query}%")
        )
    
    challenges = query.offset(skip).limit(limit).all()
    return challenges

@router.post("/challenges/{challenge_id}/submissions", response_model=Submission)
async def create_submission(challenge_id: int, submission: SubmissionCreate, db: Session = Depends(get_db)):
    """تقديم حل للتحدي"""
    challenge = db.query(InnovationChallenge).filter(InnovationChallenge.id == challenge_id).first()
    if not challenge:
        raise HTTPException(status_code=404, detail="التحدي غير موجود")
    
    db_submission = ChallengeSubmission(**submission.dict())
    db.add(db_submission)
    
    # تحديث إحصائيات التحدي
    challenge.submission_count += 1
    db.commit()
    db.refresh(db_submission)
    
    return db_submission

# === نقاط نهاية الإحصائيات ===

@router.get("/stats/innovation", response_model=InnovationStats)
async def get_innovation_stats(db: Session = Depends(get_db)):
    """الحصول على إحصائيات الابتكار العامة"""
    total_labs = db.query(InnovationLab).count()
    active_labs = db.query(InnovationLab).filter(InnovationLab.status == "active").count()
    
    total_projects = db.query(InnovationProject).count()
    active_projects = db.query(InnovationProject).filter(InnovationProject.status == "active").count()
    completed_projects = db.query(InnovationProject).filter(InnovationProject.status == "completed").count()
    
    total_experiments = db.query(LabExperiment).count()
    successful_experiments = db.query(LabExperiment).filter(LabExperiment.status == "completed").count()
    
    total_patents = db.query(IntellectualProperty).filter(IntellectualProperty.type == "patent").count()
    
    active_challenges = db.query(InnovationChallenge).filter(InnovationChallenge.status == "active").count()
    total_participants = db.query(ChallengeSubmission).distinct(ChallengeSubmission.submitter_id).count()
    
    return InnovationStats(
        total_labs=total_labs,
        active_labs=active_labs,
        total_projects=total_projects,
        active_projects=active_projects,
        completed_projects=completed_projects,
        total_experiments=total_experiments,
        successful_experiments=successful_experiments,
        total_patents=total_patents,
        active_challenges=active_challenges,
        total_participants=total_participants
    )

@router.get("/stats/user/{user_id}", response_model=UserInnovationStats)
async def get_user_innovation_stats(user_id: int, db: Session = Depends(get_db)):
    """الحصول على إحصائيات الابتكار للمستخدم"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    owned_projects = db.query(InnovationProject).filter(InnovationProject.owner_id == user_id).count()
    
    # المشاريع التي يشارك فيها المستخدم
    # المشاريع التي يشارك فيها المستخدم (باستخدام العلاقة المباشرة)
    participated_projects = db.query(InnovationProject).filter(
        InnovationProject.team_members.any(id=user_id)
    ).count()
    
    completed_projects = db.query(InnovationProject).filter(
        InnovationProject.owner_id == user_id,
        InnovationProject.status == "completed"
    ).count()
    
    experiments_conducted = db.query(LabExperiment).filter(
        LabExperiment.project_id.in_(
            db.query(InnovationProject.id).filter(
                InnovationProject.owner_id == user_id
            )
        )
    ).count()
    
    patents_filed = db.query(IntellectualProperty).filter(
        IntellectualProperty.project_id.in_(
            db.query(InnovationProject.id).filter(
                InnovationProject.owner_id == user_id
            )
        )
    ).count()
    
    challenges_won = db.query(ChallengeSubmission).filter(
        ChallengeSubmission.submitter_id == user_id,
        ChallengeSubmission.is_winner == True
    ).count()
    
    # حساب نقاط المساهمة (يمكن تطويرها بناءً على معايير متقدمة)
    total_contribution = (
        owned_projects * 10 +
        participated_projects * 5 +
        completed_projects * 20 +
        experiments_conducted * 3 +
        patents_filed * 50 +
        challenges_won * 30
    )
    
    return UserInnovationStats(
        owned_projects=owned_projects,
        participated_projects=participated_projects,
        completed_projects=completed_projects,
        experiments_conducted=experiments_conducted,
        patents_filed=patents_filed,
        challenges_won=challenges_won,
        total_contribution=total_contribution
    )

# === نقاط نهاية البحث المتقدم ===

@router.get("/search/projects")
async def search_projects(
    query: str = Query(..., description="نص البحث"),
    category: Optional[str] = None,
    technologies: Optional[List[str]] = Query(None),
    db: Session = Depends(get_db)
):
    """بحث متقدم في المشاريع"""
    search_query = db.query(InnovationProject).filter(
        InnovationProject.name.ilike(f"%{query}%") |
        InnovationProject.description.ilike(f"%{query}%")
    )
    
    if category:
        search_query = search_query.filter(InnovationProject.category == category)
    
    if technologies:
        for tech in technologies:
            search_query = search_query.filter(InnovationProject.technologies.contains([tech]))
    
    projects = search_query.all()
    return projects

@router.get("/search/resources")
async def search_resources(
    query: str = Query(..., description="نص البحث"),
    resource_type: Optional[str] = None,
    lab_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """بحث في الموارد"""
    search_query = db.query(LabResource).join(InnovationLab).filter(
        LabResource.name.ilike(f"%{query}%") |
        LabResource.description.ilike(f"%{query}%")
    )
    
    if resource_type:
        search_query = search_query.filter(LabResource.resource_type == resource_type)
    
    if lab_type:
        search_query = search_query.filter(InnovationLab.lab_type == lab_type)
    
    resources = search_query.all()
    return resources

# === نقاط نهاية التوصيات ===

@router.get("/recommendations/projects/{user_id}")
async def get_project_recommendations(user_id: int, limit: int = 10, db: Session = Depends(get_db)):
    """الحصول على توصيات مشاريع للمستخدم"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    # خوارزمية توصية مبسطة (يمكن تطويرها باستخدام الذكاء الاصطناعي)
    # حالياً تعيد المشاريع النشطة في نفس فئة اهتمامات المستخدم
    recommendations = db.query(InnovationProject).filter(
        InnovationProject.status == "active",
        InnovationProject.owner_id != user_id  # استبعاد مشاريع المستخدم نفسه
    ).limit(limit).all()
    
    return recommendations

@router.get("/recommendations/challenges/{user_id}")
async def get_challenge_recommendations(user_id: int, limit: int = 10, db: Session = Depends(get_db)):
    """الحصول على توصيات تحديات للمستخدم"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    # خوارزمية توصية مبسطة
    recommendations = db.query(InnovationChallenge).filter(
        InnovationChallenge.status == "active"
    ).limit(limit).all()
    
    return recommendations
