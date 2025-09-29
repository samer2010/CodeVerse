import React from 'react';
import {
  Card,
  CardContent,
  CardActions,
  Typography,
  Button,
  Chip,
  Box,
  LinearProgress
} from '@mui/material';
import { Security } from '@mui/icons-material';

interface InnovationProjectCardProps {
  project: {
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
  };
  onViewDetails?: (projectId: string) => void;
  onJoinTeam?: (projectId: string) => void;
}

const InnovationProjectCard: React.FC<InnovationProjectCardProps> = ({
  project,
  onViewDetails,
  onJoinTeam
}) => {
  const getStageLabel = (stage: string) => {
    switch (stage) {
      case 'idea': return 'فكرة';
      case 'prototype': return 'نموذج أولي';
      case 'mvp': return 'MVP';
      case 'production': return 'إنتاج';
      default: return stage;
    }
  };

  return (
    <Card>
      <CardContent>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', mb: 2 }}>
          <Typography variant="h6">{project.name}</Typography>
          <Chip
            label={getStageLabel(project.stage)}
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
        <Button size="small" onClick={() => onViewDetails?.(project.id)}>
          عرض التفاصيل
        </Button>
        <Button size="small" color="primary" onClick={() => onJoinTeam?.(project.id)}>
          انضم إلى الفريق
        </Button>
      </CardActions>
    </Card>
  );
};

export default InnovationProjectCard;