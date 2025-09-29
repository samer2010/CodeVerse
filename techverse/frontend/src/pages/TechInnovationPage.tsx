
import React, { useState, useEffect } from 'react';
import {
  Box,
  Grid,
  Paper,
  Typography,
  Tabs,
  Tab,
  Card,
  CardContent,
  CardActions,
  Button,
  Chip,
  Avatar,
  IconButton,
  Badge,
  Divider,
  List,
  ListItem,
  ListItemText,
  ListItemAvatar,
  LinearProgress,
  Fab,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Stepper,
  Step,
  StepLabel,
  StepContent
} from '@mui/material';
import {
  Science,
  Group,
  TrendingUp,
  Assignment,
  PlayArrow,
  Add,
  Search,
  FilterList,
  Lightbulb,
  Code,
  Security,
  Biotech,
  Memory,
  Cloud,
  Timeline,
  CheckCircle,
  Schedule,
  Warning,
  Error as ErrorIcon
} from '@mui/icons-material';
import { useAuth } from '../contexts/AuthContext';

interface InnovationLab {
  id: string;
  name: string;
  description: string;
  labType: 'ai' | 'blockchain' | 'iot' | 'quantum' | 'biotech';
  status: 'active' | 'inactive' | 'maintenance';
  capacity: number;
  currentUsage: number;
  computePower: string;
  accessLevel: 'basic' | 'premium' | 'enterprise';
  rating: number;
}

interface InnovationProject {
  id: string;
  name: string;
  description: string;
  category: string;
  status: 'draft' | 'active' | 'completed' | 'cancelled';
  stage: 'idea' | 'prototype' | 'mvp' | 'production';
  owner: string;
  teamSize: number;
  progress: number;
  budgetRequired: number;
  budgetSecured: number;
  technologies: string[];
  hasPatent: boolean;
  createdAt: string;
}

interface InnovationChallenge {
  id: string;
  title: string;
  description: string;
  category: string;
  difficulty: 'beginner' | 'intermediate' | 'advanced' | 'expert';
  status: 'active' | 'completed' | 'cancelled';
  prizeAmount: number;
  participantCount: number;
  submissionDeadline: string;
}

const TechInnovationPage: React.FC = () => {
  const { user } = useAuth();
  const [activeTab, setActiveTab] = useState(0);
  const [selectedLab, setSelectedLab] = useState<string | null>(null);
  const [selectedProject, setSelectedProject] = useState<string | null>(null);
  const [createProjectDialog, setCreateProjectDialog] = useState(false);
  const [joinLabDialog, setJoinLabDialog] = useState(false);

  // بيانات تجريبية
  const [labs, setLabs] = useState<InnovationLab[]>([
    {
      id: '1',
      name: 'مختبر الذكاء الاصطناعي المتقدم',
      description: 'مختبر متخصص في تطوير نماذج الذكاء الاصطناعي والتعلم العميق',
      labType: 'ai',
      status: 'active',
      capacity: 50,
      currentUsage: 32,
      computePower: '100 GPU instances',
      accessLevel: 'premium',
      rating: 4.8
    },
    {
      id: '2',
      name: 'مختبر البلوك تشين',
      description: 'تطوير عقود ذكية وتطبيقات لامركزية',
      labType: 'blockchain',
      status: 'active',
      capacity: 30,
      currentUsage: 18,
      computePower: 'Ethereum testnet',
      accessLevel: 'basic',
      rating: 4.5
    },
    {
      id: '3',
      name: 'مختبر الحوسبة الكمومية',
      description: 'تجارب ومحاكاة في الحوسبة الكمومية',
      labType: 'quantum',
      status: 'maintenance',
      capacity: 20,
      currentUsage: 5,
      computePower: 'IBM Quantum',
      accessLevel: 'enterprise',
      rating: 4.9
    }
  ]);

  const [projects, setProjects] = useState<InnovationProject[]>([
    {
      id: '1',
      name: 'نظام تشخيص طبي بالذكاء الاصطناعي',
      description: 'تطوير نظام ذكي لتشخيص الأمراض باستخدام التعلم العميق',
      category: 'ai',
      status: 'active',
      stage: 'prototype',
      owner: 'د. أحمد محمد',
      teamSize: 5,
      progress: 65,
      budgetRequired: 50000,
      budgetSecured: 25000,
      technologies: ['Python', 'TensorFlow', 'PyTorch', 'OpenCV'],
      hasPatent: true,
      createdAt: '2024-01-15'
    },
    {
      id: '2',
      name: 'منصة تمويل لامركزية',
      description: 'منصة تمويل جماعي تعمل بتقنية البلوك تشين',
      category: 'blockchain',
      status: 'active',
      stage: 'mvp',
      owner: 'سارة عبدالله',
      teamSize: 8,
      progress: 40,
      budgetRequired: 75000,
      budgetSecured: 15000,
      technologies: ['Solidity', 'React', 'Web3.js', 'IPFS'],
      hasPatent: false,
      createdAt: '2024-02-20'
    }
  ]);

  const [challenges, setChallenges] = useState<InnovationChallenge[]>([
    {
      id: '1',
      title: 'تحدي تحسين كفاءة الطاقة',
      description: 'تطوير حلول مبتكرة لتحسين كفاءة استهلاك الطاقة في المباني',
      category: 'iot',
      difficulty: 'advanced',
      status: 'active',
      prizeAmount: 10000,
      participantCount: 45,
      submissionDeadline: '2024-06-30'
    },
    {
      id: '2',
      title: 'مسابقة تطبيقات الصحة الرقمية',
      description: 'تصميم تطبيقات مبتكرة لتحسين الرعاية الصحية',
      category: 'biotech',
      difficulty: 'intermediate',
      status: 'active',
      prizeAmount: 15000,
      participantCount: 78,
      submissionDeadline: '2024-07-15'
    }
  ]);

  const getLabIcon = (labType: string) => {
    switch (labType) {
      case 'ai': return <Code />;
      case 'blockchain': return <Security />;
      case 'iot': return <Cloud />;
      case 'quantum': return <Memory />;
      case 'biotech': return <Biotech />;
      default: return <Science />;
    }
  };

  const getLabColor = (labType: string) => {
    switch (labType) {
      case 'ai': return '#2196f3';
      case 'blockchain': return '#4caf50';
      case 'iot': return '#ff9800';
      case 'quantum': return '#9c27b0';
      case 'biotech': return '#f44336';
      default: return '#607d8b';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return 'success';
      case 'inactive': return 'default';
      case 'maintenance': return 'warning';
      default: return 'default';
    }
  };

  const handleCreateProject = () => {
    setCreateProjectDialog(true);
  };

  const handleJoinLab = (labId: string) => {
    setSelectedLab(labId);
    setJoinLabDialog(true);
  };

  const handleStartExperiment = (labId: string) => {
    // بدء تجربة جديدة في المختبر
    console.log('بدء تجربة في المختبر:', labId);
  };

  return (
    <Box sx={{ p: 3 }}>
      {/* رأس الصفحة */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="h3" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
          <Science sx={{ mr: 2, color: 'primary.main' }} />
          TechInnovation - منصة الابتكار المتقدم
        </Typography>
        <Typography variant="h6" color="text.secondary">
          مختبرات افتراضية، مشاريع مبتكرة، وتحديات تقنية لتحويل الأفكار إلى واقع
        </Typography>
      </Box>

      {/* إحصائيات سريعة */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Paper sx={{ p: 2, textAlign: 'center' }}>
            <Typography variant="h4" color="primary">
              {labs.length}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              مختبر افتراضي
            </Typography>
          </Paper>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Paper sx={{ p: 2, textAlign: 'center' }}>
            <Typography variant="h4" color="primary">
              {projects.length}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              مشروع نشط
            </Typography>
          </Paper>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Paper sx={{ p: 2, textAlign: 'center' }}>
            <Typography variant="h4" color="primary">
              {challenges.length}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              تحدي تقني
            </Typography>
          </Paper>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Paper sx={{ p: 2, textAlign: 'center' }}>
            <Typography variant="h4" color="primary">
              {labs.reduce((sum, lab) => sum + lab.currentUsage, 0)}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              باحث نشط
            </Typography>
          </Paper>
        </Grid>
      </Grid>

      {/* علامات التبويب الرئيسية */}
      <Paper sx={{ mb: 3 }}>
        <Tabs
          value={activeTab}
          onChange={(_, newValue) => setActiveTab(newValue)}
          variant="fullWidth"
        >
          <Tab label="المختبرات الافتراضية" icon={<Science />} />
          <Tab label="المشاريع المبتكرة" icon={<Lightbulb />} />
          <Tab label="التحديات التقنية" icon={<Assignment />} />
          <Tab label="الإحصائيات والتقارير" icon={<TrendingUp />} />
        </Tabs>
      </Paper>

      {/* محتوى علامات التبويب */}
      {activeTab === 0 && (
        <Grid container spacing={3}>
          {labs.map((lab) => (
            <Grid item xs={12} md={6} lg={4} key={lab.id}>
              <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <CardContent sx={{ flexGrow: 1 }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                    <Avatar sx={{ bgcolor: getLabColor(lab.labType), mr: 2 }}>
                      {getLabIcon(lab.labType)}
                    </Avatar>
                    <Box>
                      <Typography variant="h6">{lab.name}</Typography>
                      <Chip
                        label={lab.status === 'active' ? 'نشط' : 
                               lab.status === 'maintenance' ? 'صيانة' : 'غير نشط'}
                        color={getStatusColor(lab.status)}
                        size="small"
                      />
                    </Box>
                  </Box>

                  <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                    {lab.description}
                  </Typography>

                  <Box sx={{ mb: 2 }}>
                    <Typography variant="body2" gutterBottom>
                      السعة: {lab.currentUsage}/{lab.capacity} باحث
                    </Typography>
                    <LinearProgress
                      variant="determinate"
                      value={(lab.currentUsage / lab.capacity) * 100}
                      sx={{ mb: 1 }}
                    />
                  </Box>

                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                    <Typography variant="body2">قوة الحوسبة:</Typography>
                    <Typography variant="body2" fontWeight="bold">
                      {lab.computePower}
                    </Typography>
                  </Box>

                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                    <Typography variant="body2">مستوى الوصول:</Typography>
                    <Chip label={lab.accessLevel} size="small" variant="outlined" />
                  </Box>

                  <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                    <Typography variant="body2">التقييم:</Typography>
                    <Box sx={{ display: 'flex', alignItems: 'center' }}>
                      <Typography variant="body2" sx={{ mr: 1 }}>
                        {lab.rating}
                      </Typography>
                      <TrendingUp color="primary" fontSize="small" />
                    </Box>
                  </Box>
                </CardContent>

                <CardActions>
                  <Button
                    size="small"
                    onClick={() => handleJoinLab(lab.id)}
                    disabled={lab.status !== 'active'}
                  >
                    انضم إلى المختبر
                  </Button>
                  <Button
                    size="small"
                    onClick={() => handleStartExperiment(lab.id)}
                    disabled={lab.status !== 'active'}
                  >
                    ابدأ تجربة
                  </Button>
                </CardActions>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}

      {activeTab === 1 && (
        <Box>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
            <Typography variant="h5">المشاريع المبتكرة</Typography>
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={handleCreateProject}
            >
              مشروع جديد
            </Button>
          </Box>

          <Grid container spacing={3}>
            {projects.map((project) => (
              <Grid item xs={12} md={6} key={project.id}>
                <Card>
                  <CardContent>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', mb: 2 }}>
                      <Typography variant="h6">{project.name}</Typography>
                      <Chip
                        label={project.stage === 'idea' ? 'فكرة' :
                               project.stage === 'prototype' ? 'نموذج أولي' :
                               project.stage === 'mvp' ? 'MVP' : 'إنتاج'}
                        color="primary"
                        size="small"
                      />
                    </Box>

                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      {project.description}
                    </Typography>

                    <Box sx={{ mb: 2 }}>
                      <Typography variant="body2" gutterBottom>
                        التقدم: {project.progress}%
                      </Typography>
                      <LinearProgress
                        variant="determinate"
                        value={project.progress}
                        color={project.progress >= 80 ? 'success' : 'primary'}
                      />
                    </Box>

                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                      <Typography variant="body2">المالك:</Typography>
                      <Typography variant="body2" fontWeight="bold">
                        {project.owner}
                      </Typography>
                    </Box>

                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                      <Typography variant="body2">حجم الفريق:</Typography>
                      <Typography variant="body2">{project.teamSize} أعضاء</Typography>
                    </Box>

                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
                      <Typography variant="body2">التمويل:</Typography>
                      <Typography variant="body2">
                        {project.budgetSecured.toLocaleString()} / {project.budgetRequired.toLocaleString()} TechCoin
                      </Typography>
                    </Box>

                    <Box sx={{ mb: 2 }}>
                      <Typography variant="body2" gutterBottom>التقنيات:</Typography>
                      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                        {project.technologies.map((tech, index) => (
                          <Chip key={index} label={tech} size="small" variant="outlined" />
                        ))}
                      </Box>
                    </Box>

                    {project.hasPatent && (
                      <Chip
                        icon={<Security />}
                        label="محظوظ ببراءة اختراع"
                        color="success"
                        size="small"
                        sx={{ mb: 2 }}
                      />
                    )}
                  </CardContent>

                  <CardActions>
                    <Button size="small">عرض التفاصيل</Button>
                    <Button size="small" color="primary">انضم إلى الفريق</Button>
                  </CardActions>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Box>
      )}

      {activeTab === 2 && (
        <Box>
          <Typography variant="h5" gutterBottom>التحديات التقنية</Typography>
          
          <Grid container spacing={3}>
            {challenges.map((challenge) => (
              <Grid item xs={12} md={6} key={challenge.id}>
                <Card sx={{ position: 'relative' }}>
                  <CardContent>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', mb: 2 }}>
                      <Typography variant="h6">{challenge.title}</Typography>
                      <Chip
                        label={challenge.difficulty === 'beginner' ? 'مبتدئ' :
                               challenge.difficulty === 'intermediate' ? 'متوسط' :
                               challenge.difficulty === 'advanced' ? 'متقدم' : 'خبير'}
                        color={challenge.difficulty === 'beginner' ? 'success' :
                               challenge.difficulty === 'intermediate' ? 'warning' :
                               challenge.difficulty === 'advanced' ? 'error' : 'secondary'}
                        size="small"
                      />
                    </Box>

                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      {challenge.description}
                    </Typography>

                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                      <Typography variant="body2">الجائزة:</Typography>
                      <Typography variant="body2" fontWeight="bold" color="primary">
                        {challenge.prizeAmount.toLocaleString()} TechCoin
                      </Typography>
                    </Box>

                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                      <Typography variant="body2">المشاركون:</Typography>
                      <Typography variant="body2">{challenge.participantCount} مشارك</Typography>
                    </Box>

                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
                      <Typography variant="body2">آخر موعد للتقديم:</Typography>
                      <Typography variant="body2" color="text.secondary">
                        {new Date(challenge.submissionDeadline).toLocaleDateString('ar-EG')}
                      </Typography>
                    </Box>

                    <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5, mb: 2 }}>
                      <Chip label={challenge.category} size="small" variant="outlined" />
                      <Chip
                        label={challenge.status === 'active' ? 'نشط' : 'منتهي'}
                        color={challenge.status === 'active' ? 'success' : 'default'}
                        size="small"
                      />
                    </Box>
                  </CardContent>

                  <CardActions>
                    <Button size="small" color="primary">عرض التفاصيل</Button>
                    <Button size="small" variant="contained">شارك في التحدي</Button>
                  </CardActions>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Box>
      )}

      {activeTab === 3 && (
        <Box>
          <Typography variant="h5" gutterBottom>الإحصائيات والتقارير</Typography>
          
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Paper sx={{ p: 3 }}>
                <Typography variant="h6" gutterBottom>توزيع المشاريع حسب المرحلة</Typography>
                {/* مخطط دائري سيتم إضافته لاحقاً */}
                <Box sx={{ height: 200, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <Typography variant="body2" color="text.secondary">
                    مخطط التوزيع سيظهر هنا
                  </Typography>
                </Box>
              </Paper>
            </Grid>

            <Grid item xs={12} md={6}>
              <Paper sx={{ p: 3 }}>
                <Typography variant="h6" gutterBottom>نشاط المختبرات</Typography>
                {/* مخطط شريطي سيتم إضافته لاحقاً */}
                <Box sx={{ height: 200, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <Typography variant="body2" color="text.secondary">
                    مخطط النشاط سيظهر هنا
                  </Typography>
                </Box>
              </Paper>
            </Grid>

            <Grid item xs={12}>
              <Paper sx={{ p: 3 }}>
                <Typography variant="h6" gutterBottom>أحدث الإنجازات</Typography>
                <List>
                  <ListItem>
                    <ListItemAvatar>
                      <Avatar>
                        <CheckCircle />
                      </Avatar>
                    </ListItemAvatar>
                    <ListItemText
                      primary="اكتمال مشروع نظام التشخيص الطبي"
                      secondary="تم الانتهاء من المرحلة الأولى بنجاح"
                    />
                  </ListItem>
                  <ListItem>
                    <ListItemAvatar>
                      <Avatar>
                        <TrendingUp />
                      </Avatar>
                    </ListItemAvatar>
                    <ListItemText
                      primary="زيادة عدد الباحثين النشطين"
                      secondary="+15 باحث جديد هذا الشهر"
                    />
                  </ListItem>
                  <ListItem>
                    <ListItemAvatar>
                      <Avatar>
                        <Security />
                      </Avatar>
                    </ListItemAvatar>
                    <ListItemText
                      primary="تسجيل براءة اختراع جديدة"
                      secondary="نظام أمان مبتكر للبيانات الطبية"
                    />
                  </ListItem>
                </List>
              </Paper>
            </Grid>
          </Grid>
        </Box>
      )}

      {/* زر إنشاء مشروع عائم */}
      <Fab
        color="primary"
        aria-label="add"
        sx={{ position: 'fixed', bottom: 16, right: 16 }}
        onClick={handleCreateProject}
      >
        <Add />
      </Fab>

      {/* حوار إنشاء مشروع جديد */}
      <Dialog open={createProjectDialog} onClose={() => setCreateProjectDialog(false)} maxWidth="md" fullWidth>
        <DialogTitle>إنشاء مشروع مبتكر جديد</DialogTitle>
        <DialogContent>
          <Grid container spacing={2} sx={{ mt: 1 }}>
            <Grid item xs={12}>
              <TextField fullWidth label="اسم المشروع" variant="outlined" />
            </Grid>
            <Grid item xs={12}>
              <TextField fullWidth label="وصف المشروع" variant="outlined" multiline rows={3} />
            </Grid>
            <Grid item xs={12} sm={6}>
              <FormControl fullWidth>
                <InputLabel>الفئة</InputLabel>
                <Select label="الفئة">
                  <MenuItem value="ai">الذكاء الاصطناعي</MenuItem>
                  <MenuItem value="blockchain">البلوك تشين</MenuItem>
                  <MenuItem value="iot">إنترنت الأشياء</MenuItem>
                  <MenuItem value="quantum">الحوسبة الكمومية</MenuItem>
                  <MenuItem value="biotech">التكنولوجيا الحيوية</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6}>
              <FormControl fullWidth>
                <InputLabel>المرحلة</InputLabel>
                <Select label="المرحلة">
                  <MenuItem value="idea">فكرة</MenuItem>
                  <MenuItem value="prototype">نموذج أولي</MenuItem>
                  <MenuItem value="mvp">MVP</MenuItem>
                  <MenuItem value="production">إنتاج</MenuItem>
                </Select>
              </FormControl>
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setCreateProjectDialog(false)}>إلغاء</Button>
          <Button variant="contained">إنشاء المشروع</Button>
        </DialogActions>
      </Dialog>

      {/* حوار الانضمام إلى مختبر */}
      <Dialog open={joinLabDialog} onClose={() => setJoinLabDialog(false)}>
        <DialogTitle>الانضمام إلى مختبر</DialogTitle>
        <DialogContent>
          <Typography variant="body2" sx={{ mb: 2 }}>
            هل تريد الانضمام إلى هذا المختبر؟ ستتمكن من الوصول إلى موارده وأدواته.
          </Typography>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setJoinLabDialog(false)}>إلغاء</Button>
          <Button variant="contained">تأكيد الانضمام</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default TechInnovationPage;