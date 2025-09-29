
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
  TextField,
  Button,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  Avatar,
  IconButton,
  List,
  ListItem,
  ListItemText,
  ListItemAvatar,
  Divider,
  Switch,
  FormControlLabel,
  Slider,
  CircularProgress,
  Alert,
  Badge
} from '@mui/material';
import {
  Translate,
  RecordVoiceOver,
  History,
  Language,
  AutoAwesome,
  Speed,
  VolumeUp,
  Download,
  Share,
  Favorite,
  Star,
  Group,
  Public
} from '@mui/icons-material';
import { useAuth } from '../contexts/AuthContext';

interface LanguageOption {
  code: string;
  name: string;
  nativeName: string;
  direction: 'ltr' | 'rtl';
}

interface TranslationHistory {
  id: string;
  sourceText: string;
  translatedText: string;
  sourceLanguage: string;
  targetLanguage: string;
  confidence: number;
  timestamp: Date;
  domain?: string;
}

interface TranslationEngine {
  id: string;
  name: string;
  provider: string;
  supportedLanguages: string[];
  speed: number; // 1-10
  accuracy: number; // 1-10
}

const TranslationPage: React.FC = () => {
  const { user } = useAuth();
  const [activeTab, setActiveTab] = useState(0);
  const [sourceLanguage, setSourceLanguage] = useState('auto');
  const [targetLanguage, setTargetLanguage] = useState('en');
  const [sourceText, setSourceText] = useState('');
  const [translatedText, setTranslatedText] = useState('');
  const [isTranslating, setIsTranslating] = useState(false);
  const [translationHistory, setTranslationHistory] = useState<TranslationHistory[]>([]);
  const [selectedEngine, setSelectedEngine] = useState('auto');
  const [translationDomain, setTranslationDomain] = useState('general');
  const [voiceInput, setVoiceInput] = useState(false);
  const [confidence, setConfidence] = useState(0);
  const [languages, setLanguages] = useState<LanguageOption[]>([]);
  const [engines, setEngines] = useState<TranslationEngine[]>([]);

  // Sample data - in production, this would come from API
  useEffect(() => {
    // Mock languages data
    const mockLanguages: LanguageOption[] = [
      { code: 'auto', name: 'Auto Detect', nativeName: 'Auto Detect', direction: 'ltr' },
      { code: 'ar', name: 'Arabic', nativeName: 'العربية', direction: 'rtl' },
      { code: 'en', name: 'English', nativeName: 'English', direction: 'ltr' },
      { code: 'es', name: 'Spanish', nativeName: 'Español', direction: 'ltr' },
      { code: 'fr', name: 'French', nativeName: 'Français', direction: 'ltr' },
      { code: 'de', name: 'German', nativeName: 'Deutsch', direction: 'ltr' },
      { code: 'zh', name: 'Chinese', nativeName: '中文', direction: 'ltr' },
      { code: 'ja', name: 'Japanese', nativeName: '日本語', direction: 'ltr' },
      { code: 'ru', name: 'Russian', nativeName: 'Русский', direction: 'ltr' },
      { code: 'hi', name: 'Hindi', nativeName: 'हिन्दी', direction: 'ltr' }
    ];

    // Mock engines data
    const mockEngines: TranslationEngine[] = [
      {
        id: 'auto',
        name: 'Auto Select',
        provider: 'TechVerse AI',
        supportedLanguages: ['ar', 'en', 'es', 'fr', 'de', 'zh', 'ja', 'ru', 'hi'],
        speed: 9,
        accuracy: 9
      },
      {
        id: 'neural',
        name: 'Neural Translator',
        provider: 'TechVerse AI',
        supportedLanguages: ['ar', 'en', 'es', 'fr', 'de'],
        speed: 8,
        accuracy: 10
      },
      {
        id: 'fast',
        name: 'Fast Translator',
        provider: 'TechVerse AI',
        supportedLanguages: ['ar', 'en', 'es', 'fr', 'de', 'zh', 'ja', 'ru', 'hi'],
        speed: 10,
        accuracy: 7
      },
      {
        id: 'premium',
        name: 'Premium Translator',
        provider: 'TechVerse AI',
        supportedLanguages: ['ar', 'en', 'es', 'fr', 'de', 'zh', 'ja', 'ru', 'hi'],
        speed: 7,
        accuracy: 10
      }
    ];

    setLanguages(mockLanguages);
    setEngines(mockEngines);

    // Load translation history from localStorage (mock)
    const savedHistory = localStorage.getItem('translationHistory');
    if (savedHistory) {
      setTranslationHistory(JSON.parse(savedHistory));
    }
  }, []);

  const handleTranslate = async () => {
    if (!sourceText.trim()) return;

    setIsTranslating(true);
    
    // Simulate API call delay
    await new Promise(resolve => setTimeout(resolve, 1000));

    // Mock translation logic
    let translated = '';
    if (sourceLanguage === 'ar' && targetLanguage === 'en') {
      translated = `Translated from Arabic: ${sourceText}`;
    } else if (sourceLanguage === 'en' && targetLanguage === 'ar') {
      translated = `النص المترجم من الإنجليزية: ${sourceText}`;
    } else {
      translated = `[${sourceLanguage} → ${targetLanguage}]: ${sourceText}`;
    }

    setTranslatedText(translated);
    setConfidence(0.85);

    // Save to history
    const newHistoryItem: TranslationHistory = {
      id: Date.now().toString(),
      sourceText,
      translatedText: translated,
      sourceLanguage: sourceLanguage === 'auto' ? 'ar' : sourceLanguage,
      targetLanguage,
      confidence: 0.85,
      timestamp: new Date(),
      domain: translationDomain
    };

    const updatedHistory = [newHistoryItem, ...translationHistory.slice(0, 49)];
    setTranslationHistory(updatedHistory);
    localStorage.setItem('translationHistory', JSON.stringify(updatedHistory));

    setIsTranslating(false);
  };

  const handleVoiceInput = () => {
    setVoiceInput(!voiceInput);
    // In production, this would start/stop voice recording
    if (!voiceInput) {
      // Start voice recording
      console.log('Starting voice recording...');
    } else {
      // Stop voice recording
      console.log('Stopping voice recording...');
    }
  };

  const handleSwapLanguages = () => {
    const temp = sourceLanguage;
    setSourceLanguage(targetLanguage);
    setTargetLanguage(temp);
    
    // Also swap texts
    const tempText = sourceText;
    setSourceText(translatedText);
    setTranslatedText(tempText);
  };

  const handleCopyText = (text: string) => {
    navigator.clipboard.writeText(text);
  };

  const handleShareTranslation = (historyItem: TranslationHistory) => {
    // In production, this would share the translation
    console.log('Sharing translation:', historyItem);
  };

  const handleSaveFavorite = (historyItem: TranslationHistory) => {
    // In production, this would save to favorites
    console.log('Saving to favorites:', historyItem);
  };

  const getLanguageName = (code: string) => {
    const lang = languages.find(l => l.code === code);
    return lang ? lang.name : code;
  };

  const getLanguageNativeName = (code: string) => {
    const lang = languages.find(l => l.code === code);
    return lang ? lang.nativeName : code;
  };

  const getEngine = (id: string) => {
    return engines.find(e => e.id === id) || engines[0];
  };

  return (
    <Box sx={{ p: 3 }}>
      {/* Header */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="h3" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
          <Translate sx={{ mr: 2, color: 'primary.main' }} />
          TechTranslate - الترجمة الفورية
        </Typography>
        <Typography variant="h6" color="text.secondary">
          ترجمة متقدمة تدعم 100 لغة مع دعم الصوت والنصوص المتخصصة
        </Typography>
      </Box>

      {/* Quick Stats */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={6} sm={3}>
          <Paper sx={{ p: 2, textAlign: 'center' }}>
            <Typography variant="h4" color="primary">
              100+
            </Typography>
            <Typography variant="body2" color="text.secondary">
              لغة مدعومة
            </Typography>
          </Paper>
        </Grid>
        <Grid item xs={6} sm={3}>
          <Paper sx={{ p: 2, textAlign: 'center' }}>
            <Typography variant="h4" color="primary">
              <Speed sx={{ fontSize: 'inherit' }} />
            </Typography>
            <Typography variant="body2" color="text.secondary">
              ترجمة فورية
            </Typography>
          </Paper>
        </Grid>
        <Grid item xs={6} sm={3}>
          <Paper sx={{ p: 2, textAlign: 'center' }}>
            <Typography variant="h4" color="primary">
              <VolumeUp sx={{ fontSize: 'inherit' }} />
            </Typography>
            <Typography variant="body2" color="text.secondary">
              ترجمة صوتية
            </Typography>
          </Paper>
        </Grid>
        <Grid item xs={6} sm={3}>
          <Paper sx={{ p: 2, textAlign: 'center' }}>
            <Typography variant="h4" color="primary">
              <AutoAwesome sx={{ fontSize: 'inherit' }} />
            </Typography>
            <Typography variant="body2" color="text.secondary">
              ذكاء اصطناعي
            </Typography>
          </Paper>
        </Grid>
      </Grid>

      {/* Main Translation Interface */}
      <Paper sx={{ mb: 3, p: 3 }}>
        <Grid container spacing={3}>
          {/* Source Language Section */}
          <Grid item xs={12} md={5}>
            <Box sx={{ mb: 2 }}>
              <FormControl fullWidth sx={{ mb: 2 }}>
                <InputLabel>اللغة المصدر</InputLabel>
                <Select
                  value={sourceLanguage}
                  onChange={(e) => setSourceLanguage(e.target.value)}
                  label="اللغة المصدر"
                >
                  {languages.map((lang) => (
                    <MenuItem key={lang.code} value={lang.code}>
                      <Box sx={{ display: 'flex', alignItems: 'center' }}>
                        <Avatar sx={{ width: 24, height: 24, mr: 1, fontSize: '0.8rem' }}>
                          {lang.code.toUpperCase()}
                        </Avatar>
                        {lang.name} ({lang.nativeName})
                      </Box>
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>

              <TextField
                fullWidth
                multiline
                rows={6}
                value={sourceText}
                onChange={(e) => setSourceText(e.target.value)}
                placeholder="أدخل النص للترجمة..."
                variant="outlined"
                disabled={isTranslating}
                sx={{ 
                  '& .MuiOutlinedInput-root': {
                    direction: languages.find(l => l.code === sourceLanguage)?.direction || 'ltr'
                  }
                }}
              />
            </Box>

            <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
              <FormControlLabel
                control={
                  <Switch
                    checked={voiceInput}
                    onChange={handleVoiceInput}
                    color="primary"
                  />
                }
                label="إدخال صوتي"
              />
              
              <Button
                variant="outlined"
                startIcon={<RecordVoiceOver />}
                onClick={handleVoiceInput}
                disabled={isTranslating}
              >
                {voiceInput ? 'إيقاف التسجيل' : 'بدء التسجيل'}
              </Button>

              <Button
                variant="outlined"
                onClick={() => setSourceText('')}
                disabled={isTranslating || !sourceText}
              >
                مسح
              </Button>
            </Box>
          </Grid>

          {/* Controls Section */}
          <Grid item xs={12} md={2}>
            <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', height: '100%', justifyContent: 'center' }}>
              <IconButton
                onClick={handleSwapLanguages}
                color="primary"
                sx={{ mb: 2 }}
                disabled={isTranslating}
              >
                <Avatar sx={{ bgcolor: 'primary.main', width: 56, height: 56 }}>
                  <Language sx={{ fontSize: 32 }} />
                </Avatar>
              </IconButton>

              <Button
                variant="contained"
                onClick={handleTranslate}
                disabled={isTranslating || !sourceText.trim()}
                sx={{ mb: 2 }}
                startIcon={isTranslating ? <CircularProgress size={20} /> : <Translate />}
              >
                {isTranslating ? 'جاري الترجمة...' : 'ترجم'}
              </Button>

              <FormControl fullWidth sx={{ mb: 2 }}>
                <InputLabel>المحرك</InputLabel>
                <Select
                  value={selectedEngine}
                  onChange={(e) => setSelectedEngine(e.target.value)}
                  label="المحرك"
                >
                  {engines.map((engine) => (
                    <MenuItem key={engine.id} value={engine.id}>
                      <Box>
                        <Typography variant="body2">{engine.name}</Typography>
                        <Box sx={{ display: 'flex', gap: 1, mt: 0.5 }}>
                          <Chip label={`سرعة: ${engine.speed}/10`} size="small" />
                          <Chip label={`دقة: ${engine.accuracy}/10`} size="small" color="primary" />
                        </Box>
                      </Box>
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>

              <FormControl fullWidth>
                <InputLabel>المجال</InputLabel>
                <Select
                  value={translationDomain}
                  onChange={(e) => setTranslationDomain(e.target.value)}
                  label="المجال"
                >
                  <MenuItem value="general">عام</MenuItem>
                  <MenuItem value="technical">تقني</MenuItem>
                  <MenuItem value="medical">طبي</MenuItem>
                  <MenuItem value="legal">قانوني</MenuItem>
                  <MenuItem value="business">تجاري</MenuItem>
                </Select>
              </FormControl>
            </Box>
          </Grid>

          {/* Target Language Section */}
          <Grid item xs={12} md={5}>
            <Box sx={{ mb: 2 }}>
              <FormControl fullWidth sx={{ mb: 2 }}>
                <InputLabel>اللغة الهدف</InputLabel>
                <Select
                  value={targetLanguage}
                  onChange={(e) => setTargetLanguage(e.target.value)}
                  label="اللغة الهدف"
                >
                  {languages.filter(l => l.code !== 'auto').map((lang) => (
                    <MenuItem key={lang.code} value={lang.code}>
                      <Box sx={{ display: 'flex', alignItems: 'center' }}>
                        <Avatar sx={{ width: 24, height: 24, mr: 1, fontSize: '0.8rem' }}>
                          {lang.code.toUpperCase()}
                        </Avatar>
                        {lang.name} ({lang.nativeName})
                      </Box>
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>

              <TextField
                fullWidth
                multiline
                rows={6}
                value={translatedText}
                variant="outlined"
                placeholder="النص المترجم سيظهر هنا..."
                InputProps={{
                  readOnly: true,
                }}
                sx={{ 
                  '& .MuiOutlinedInput-root': {
                    direction: languages.find(l => l.code === targetLanguage)?.direction || 'ltr'
                  }
                }}
              />
            </Box>

            {translatedText && (
              <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                <Chip 
                  label={`ثقة: ${(confidence * 100).toFixed(1)}%`} 
                  color={confidence > 0.8 ? 'success' : confidence > 0.6 ? 'warning' : 'error'}
                />
                
                <Button
                  variant="outlined"
                  size="small"
                  onClick={() => handleCopyText(translatedText)}
                >
                  نسخ
                </Button>

                <Button
                  variant="outlined"
                  size="small"
                  startIcon={<Download />}
                >
                  تحميل
                </Button>

                <Button
                  variant="outlined"
                  size="small"
                  startIcon={<VolumeUp />}
                >
                  استمع
                </Button>
              </Box>
            )}
          </Grid>
        </Grid>
      </Paper>

      {/* Additional Features Tabs */}
      <Paper sx={{ mb: 3 }}>
        <Tabs
          value={activeTab}
          onChange={(_, newValue) => setActiveTab(newValue)}
          variant="fullWidth"
        >
          <Tab label="سجل الترجمات" icon={<History />} />
          <Tab label="الترجمة الجماعية" icon={<Group />} />
          <Tab label="المفردات المتخصصة" icon={<AutoAwesome />} />
          <Tab label="الإحصائيات" icon={<Star />} />
        </Tabs>

        <Box sx={{ p: 3 }}>
          {activeTab === 0 && (
            <Box>
              <Typography variant="h6" gutterBottom>
                سجل الترجمات الحديثة
              </Typography>
              {translationHistory.length === 0 ? (
                <Alert severity="info">
                  لا توجد ترجمات سابقة. ابدأ بالترجمة الأولى!
                </Alert>
              ) : (
                <List>
                  {translationHistory.slice(0, 10).map((item) => (
                    <ListItem key={item.id} divider>
                      <ListItemAvatar>
                        <Avatar>
                          <Translate />
                        </Avatar>
                      </ListItemAvatar>
                      <ListItemText
                        primary={
                          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                            <Typography variant="body2">
                              {getLanguageNativeName(item.sourceLanguage)} → {getLanguageNativeName(item.targetLanguage)}
                            </Typography>
                            <Chip
                              label={`${(item.confidence * 100).toFixed(1)}%`}
                              size="small"
                              color={item.confidence > 0.8 ? 'success' : item.confidence > 0.6 ? 'warning' : 'error'}
                            />
                          </Box>
                        }
                        secondary={
                          <Box>
                            <Typography variant="body2" color="text.secondary" noWrap>
                              {item.sourceText}
                            </Typography>
                            <Typography variant="body2" color="primary" noWrap>
                              {item.translatedText}
                            </Typography>
                            <Typography variant="caption" color="text.secondary">
                              {item.timestamp.toLocaleString('ar-EG')}
                            </Typography>
                          </Box>
                        }
                      />
                      <Box sx={{ display: 'flex', gap: 1 }}>
                        <IconButton size="small" onClick={() => handleShareTranslation(item)}>
                          <Share />
                        </IconButton>
                        <IconButton size="small" onClick={() => handleSaveFavorite(item)}>
                          <Favorite />
                        </IconButton>
                        <IconButton size="small" onClick={() => {
                          setSourceText(item.sourceText);
                          setSourceLanguage(item.sourceLanguage);
                          setTargetLanguage(item.targetLanguage);
                        }}>
                          <Translate />
                        </IconButton>
                      </Box>
                    </ListItem>
                  ))}
                </List>
              )}
            </Box>
          )}

          {activeTab === 1 && (
            <Box>
              <Typography variant="h6" gutterBottom>
                الترجمة الجماعية
              </Typography>
              <Alert severity="info" sx={{ mb: 2 }}>
                قم بتحميل ملف يحتوي على نصوص متعددة للترجمة الجماعية
              </Alert>
              <Button variant="contained" startIcon={<Download />}>
                تحميل ملف للترجمة
              </Button>
            </Box>
          )}

          {activeTab === 2 && (
            <Box>
              <Typography variant="h6" gutterBottom>
                المفردات المتخصصة
              </Typography>
              <Grid container spacing={2}>
                <Grid item xs={12} sm={6}>
                  <Card>
                    <CardContent>
                      <Typography variant="h6" gutterBottom>
                        <Public sx={{ mr: 1 }} />
                        مصطلحات تقنية
                      </Typography>
                      <List dense>
                        <ListItem>
                          <ListItemText primary="API" secondary="واجهة برمجة التطبيقات" />
                        </ListItem>
                        <ListItem>
                          <ListItemText primary="Blockchain" secondary="سلسلة الكتل" />
                        </ListItem>
                        <ListItem>
                          <ListItemText primary="Machine Learning" secondary="التعلم الآلي" />
                        </ListItem>
                      </List>
                    </CardContent>
                  </Card>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Card>
                    <CardContent>
                      <Typography variant="h6" gutterBottom>
                        <Public sx={{ mr: 1 }} />
                        مصطلحات طبية
                      </Typography>
                      <List dense>
                        <ListItem>
                          <ListItemText primary="MRI" secondary="التصوير بالرنين المغناطيسي" />
                        </ListItem>
                        <ListItem>
                          <ListItemText primary="Vaccine" secondary="لقاح" />
                        </ListItem>
                        <ListItem>
                          <ListItemText primary="Diagnosis" secondary="تشخيص" />
                        </ListItem>
                      </List>
                    </CardContent>
                  </Card>
                </Grid>
              </Grid>
            </Box>
          )}

          {activeTab === 3 && (
            <Box>
              <Typography variant="h6" gutterBottom>
                إحصائيات الترجمة
              </Typography>
              <Grid container spacing={3}>
                <Grid item xs={12} sm={6} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center' }}>
                    <Typography variant="h4" color="primary">
                      {translationHistory.length}
                    </Typography>
                    <Typography variant="body2">
                      ترجمة إجمالية
                    </Typography>
                  </Paper>
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center' }}>
                    <Typography variant="h4" color="primary">
                      {new Set(translationHistory.map(t => t.sourceLanguage)).size}
                    </Typography>
                    <Typography variant="body2">
                      لغة مصدر مختلفة
                    </Typography>
                  </Paper>
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center' }}>
                    <Typography variant="h4" color="primary">
                      {new Set(translationHistory.map(t => t.targetLanguage)).size}
                    </Typography>
                    <Typography variant="body2">
                      لغة هدف مختلفة
                    </Typography>
                  </Paper>
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center' }}>
                    <Typography variant="h4" color="primary">
                      {(translationHistory.reduce((sum, t) => sum + t.confidence, 0) / translationHistory.length || 0).toFixed(1)}%
                    </Typography>
                    <Typography variant="body2">
                      متوسط الثقة
                    </Typography>
                  </Paper>
                </Grid>
              </Grid>
            </Box>
          )}
        </Box>
      </Paper>

      {/* Real-time Translation Feature */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h5" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
          <Group sx={{ mr: 1 }} />
          الترجمة الفورية للمحادثات
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          ابدأ محادثة مع أشخاص يتحدثون لغات مختلفة مع ترجمة فورية
        </Typography>
        
        <Grid container spacing={2}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  محادثة فردية
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  تواصل مع شخص واحد مع ترجمة فورية ثنائية الاتجاه
                </Typography>
                <Button variant="contained" fullWidth>
                  بدء محادثة فردية
                </Button>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  محادثة جماعية
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  انضم إلى غرفة محادثة متعددة اللغات
                </Typography>
                <Button variant="contained" fullWidth>
                  انضم إلى محادثة جماعية
                </Button>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      </Paper>

      {/* Voice Translation Feature */}
      <Paper sx={{ p: 3 }}>
        <Typography variant="h5" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
          <RecordVoiceOver sx={{ mr: 1 }} />
          الترجمة الصوتية المتقدمة
        </Typography>
        
        <Grid container spacing={3}>
          <Grid item xs={12} md={4}>
            <Box sx={{ textAlign: 'center' }}>
              <Avatar sx={{ width: 80, height: 80, mx: 'auto', mb: 2, bgcolor: 'primary.main' }}>
                <VolumeUp sx={{ fontSize: 40 }} />
              </Avatar>
              <Typography variant="h6" gutterBottom>
                تحويل الكلام إلى نص
              </Typography>
              <Typography variant="body2" color="text.secondary">
                استمع إلى أي لغة واحصل على ترجمة فورية
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={12} md={4}>
            <Box sx={{ textAlign: 'center' }}>
              <Avatar sx={{ width: 80, height: 80, mx: 'auto', mb: 2, bgcolor: 'secondary.main' }}>
                <Translate sx={{ fontSize: 40 }} />
              </Avatar>
              <Typography variant="h6" gutterBottom>
                ترجمة فورية
              </Typography>
              <Typography variant="body2" color="text.secondary">
                ترجمة مباشرة بين أي لغتين مدعومتين
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={12} md={4}>
            <Box sx={{ textAlign: 'center' }}>
              <Avatar sx={{ width: 80, height: 80, mx: 'auto', mb: 2, bgcolor: 'success.main' }}>
                <RecordVoiceOver sx={{ fontSize: 40 }} />
              </Avatar>
              <Typography variant="h6" gutterBottom>
                تحويل النص إلى كلام
              </Typography>
              <Typography variant="body2" color="text.secondary">
                استمع إلى الترجمة بصوت طبيعي
              </Typography>
            </Box>
          </Grid>
        </Grid>
      </Paper>
    </Box>
  );
};

export default TranslationPage;