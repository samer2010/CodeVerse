import React from 'react';
import {
  Card,
  CardContent,
  CardActions,
  Typography,
  Button,
  Chip,
  Avatar,
  Box,
  LinearProgress
} from '@mui/material';
import { Code, Security, Cloud, Memory, Biotech, Science } from '@mui/icons-material';

interface InnovationLabCardProps {
  lab: {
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
  };
  onJoinLab?: (labId: string) => void;
  onStartExperiment?: (labId: string) => void;
}

const InnovationLabCard: React.FC<InnovationLabCardProps> = ({
  lab,
  onJoinLab,
  onStartExperiment
}) => {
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

  return (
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
          <Typography variant="body2" fontWeight="bold">
            {lab.rating} ⭐
          </Typography>
        </Box>
      </CardContent>

      <CardActions>
        <Button
          size="small"
          onClick={() => onJoinLab?.(lab.id)}
          disabled={lab.status !== 'active'}
        >
          انضم إلى المختبر
        </Button>
        <Button
          size="small"
          onClick={() => onStartExperiment?.(lab.id)}
          disabled={lab.status !== 'active'}
        >
          ابدأ تجربة
        </Button>
      </CardActions>
    </Card>
  );
};

export default InnovationLabCard;