import React, { useState, useEffect, useRef } from 'react';
import { 
  Box, 
  Grid, 
  Paper, 
  Typography, 
  Tabs, 
  Tab, 
  List, 
  ListItem, 
  ListItemText, 
  ListItemAvatar, 
  Avatar, 
  Badge,
  IconButton,
  TextField,
  Button,
  Chip,
  Divider,
  Card,
  CardContent,
  CardActions
} from '@mui/material';
import {
  Search,
  VideoCall,
  Call,
  MoreVert,
  Send,
  AttachFile,
  EmojiEmotions,
  Group,
  PersonAdd,
  Block,
  Report,
  Translate,
  Mic,
  Videocam,
  ScreenShare,
  PresentToAll,
  Chat,
  People,
  Settings
} from '@mui/icons-material';
import { useWebSocket } from '../hooks/useWebSocket';
import { useAuth } from '../contexts/AuthContext';

interface ChatRoom {
  id: string;
  name: string;
  type: 'direct' | 'group' | 'channel';
  lastMessage?: string;
  lastMessageTime?: string;
  unreadCount: number;
  participants: number;
  isOnline?: boolean;
  avatar?: string;
}

interface Message {
  id: string;
  sender: string;
  content: string;
  timestamp: string;
  type: 'text' | 'image' | 'file' | 'voice' | 'video';
  status: 'sent' | 'delivered' | 'read';
  translatedContent?: string;
  reactions?: { emoji: string; users: string[] }[];
}

interface Contact {
  id: string;
  name: string;
  email: string;
  avatar?: string;
  status: 'online' | 'offline' | 'away' | 'busy';
  lastSeen?: string;
  isBlocked: boolean;
}

const TechConnectPage: React.FC = () => {
  const { user } = useAuth();
  const { connect, sendMessage, messages, isConnected } = useWebSocket();
  const [activeTab, setActiveTab] = useState(0);
  const [selectedChat, setSelectedChat] = useState<string | null>(null);
  const [newMessage, setNewMessage] = useState('');
  const [searchTerm, setSearchTerm] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // بيانات تجريبية
  const [chatRooms, setChatRooms] = useState<ChatRoom[]>([
    {
      id: '1',
      name: 'فريق التطوير',
      type: 'group',
      lastMessage: 'هل انتهيت من المهمة؟',
      lastMessageTime: '10:30',
      unreadCount: 3,
      participants: 5
    },
    {
      id: '2',
      name: 'أحمد محمد',
      type: 'direct',
      lastMessage: 'شكراً على المساعدة!',
      lastMessageTime: '09:15',
      unreadCount: 0,
      participants: 2,
      isOnline: true
    },
    {
      id: '3',
      name: 'قناة الابتكار',
      type: 'channel',
      lastMessage: 'اجتماع جديد غداً',
      lastMessageTime: 'أمس',
      unreadCount: 12,
      participants: 50
    }
  ]);

  const [contacts, setContacts] = useState<Contact[]>([
    {
      id: '1',
      name: 'سارة أحمد',
      email: 'sara@techverse.com',
      status: 'online',
      isBlocked: false
    },
    {
      id: '2',
      name: 'محمد علي',
      email: 'mohamed@techverse.com',
      status: 'away',
      lastSeen: '2 ساعة',
      isBlocked: false
    },
    {
      id: '3',
      name: 'فاطمة حسن',
      email: 'fatima@techverse.com',
      status: 'offline',
      lastSeen: '5 أيام',
      isBlocked: false
    }
  ]);

  const [currentMessages, setCurrentMessages] = useState<Message[]>([
    {
      id: '1',
      sender: 'user1',
      content: 'مرحباً، كيف يمكنني مساعدتك؟',
      timestamp: '10:25',
      type: 'text',
      status: 'read'
    },
    {
      id: '2',
      sender: user?.id || 'current',
      content: 'أحتاج مساعدة في مشروع التخرج',
      timestamp: '10:26',
      type: 'text',
      status: 'delivered'
    },
    {
      id: '3',
      sender: 'user1',
      content: 'بالطبع، أخبرني بالمزيد عن المشروع',
      timestamp: '10:27',
      type: 'text',
      status: 'read',
      translatedContent: 'Of course, tell me more about the project'
    }
  ]);

  useEffect(() => {
    // الاتصال بـ WebSocket عند تحميل المكون
    if (user) {
      connect(`ws://localhost:8000/api/ws/techconnect/${user.id}`);
    }
  }, [user, connect]);

  useEffect(() => {
    // التمرير إلى أحدث رسالة
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [currentMessages]);

  const handleSendMessage = () => {
    if (newMessage.trim() && selectedChat) {
      const message: Message = {
        id: Date.now().toString(),
        sender: user?.id || 'current',
        content: newMessage,
        timestamp: new Date().toLocaleTimeString('ar-EG', { 
          hour: '2-digit', 
          minute: '2-digit' 
        }),
        type: 'text',
        status: 'sent'
      };

      // إرسال الرسالة عبر WebSocket
      sendMessage({
        type: 'chat_message',
        room_id: selectedChat,
        message: newMessage,
        sender: user?.id,
        timestamp: new Date().toISOString()
      });

      setCurrentMessages(prev => [...prev, message]);
      setNewMessage('');
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const startVideoCall = () => {
    if (selectedChat) {
      // بدء مكالمة فيديو
      sendMessage({
        type: 'video_call_start',
        room_id: selectedChat,
        initiator: user?.id
      });
    }
  };

  const startVoiceCall = () => {
    if (selectedChat) {
      // بدء مكالمة صوتية
      sendMessage({
        type: 'voice_call_start',
        room_id: selectedChat,
        initiator: user?.id
      });
    }
  };

  const filteredChatRooms = chatRooms.filter(room =>
    room.name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const filteredContacts = contacts.filter(contact =>
    contact.name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <Box sx={{ height: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Grid container sx={{ flex: 1, overflow: 'hidden' }}>
        {/* الشريط الجانبي */}
        <Grid item xs={12} md={4} sx={{ borderRight: 1, borderColor: 'divider' }}>
          <Paper sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
            {/* رأس الشريط الجانبي */}
            <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
              <Typography variant="h6" gutterBottom>
                TechConnect
              </Typography>
              <TextField
                fullWidth
                size="small"
                placeholder="بحث في المحادثات..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                InputProps={{
                  startAdornment: <Search sx={{ color: 'text.secondary', mr: 1 }} />
                }}
              />
            </Box>

            {/* علامات التبويب */}
            <Tabs 
              value={activeTab} 
              onChange={(_, newValue) => setActiveTab(newValue)}
              variant="fullWidth"
            >
              <Tab label="المحادثات" />
              <Tab label="جهات الاتصال" />
              <Tab label="المجموعات" />
            </Tabs>

            {/* قائمة المحادثات/جهات الاتصال */}
            <Box sx={{ flex: 1, overflow: 'auto' }}>
              {activeTab === 0 && (
                <List>
                  {filteredChatRooms.map((room) => (
                    <ListItem
                      key={room.id}
                      button
                      selected={selectedChat === room.id}
                      onClick={() => setSelectedChat(room.id)}
                      sx={{
                        borderLeft: selectedChat === room.id ? 4 : 0,
                        borderColor: 'primary.main'
                      }}
                    >
                      <ListItemAvatar>
                        <Badge
                          color={room.isOnline ? 'success' : 'default'}
                          variant={room.isOnline ? 'dot' : 'standard'}
                          overlap="circular"
                          anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
                        >
                          <Avatar>
                            {room.type === 'group' ? <Group /> : 
                             room.type === 'channel' ? <People /> : 
                             room.name.charAt(0)}
                          </Avatar>
                        </Badge>
                      </ListItemAvatar>
                      <ListItemText
                        primary={
                          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                            <Typography variant="subtitle1" noWrap>
                              {room.name}
                            </Typography>
                            <Typography variant="caption" color="text.secondary">
                              {room.lastMessageTime}
                            </Typography>
                          </Box>
                        }
                        secondary={
                          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                            <Typography variant="body2" color="text.secondary" noWrap>
                              {room.lastMessage}
                            </Typography>
                            {room.unreadCount > 0 && (
                              <Chip 
                                label={room.unreadCount} 
                                size="small" 
                                color="primary"
                                sx={{ minWidth: 20, height: 20 }}
                              />
                            )}
                          </Box>
                        }
                      />
                    </ListItem>
                  ))}
                </List>
              )}

              {activeTab === 1 && (
                <List>
                  {filteredContacts.map((contact) => (
                    <ListItem
                      key={contact.id}
                      secondaryAction={
                        <IconButton edge="end">
                          <MoreVert />
                        </IconButton>
                      }
                    >
                      <ListItemAvatar>
                        <Badge
                          color={
                            contact.status === 'online' ? 'success' :
                            contact.status === 'away' ? 'warning' :
                            contact.status === 'busy' ? 'error' : 'default'
                          }
                          variant="dot"
                          overlap="circular"
                          anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
                        >
                          <Avatar>{contact.name.charAt(0)}</Avatar>
                        </Badge>
                      </ListItemAvatar>
                      <ListItemText
                        primary={contact.name}
                        secondary={
                          contact.status === 'online' ? 'متصل الآن' :
                          contact.status === 'away' ? 'غير متاح' :
                          contact.status === 'busy' ? 'مشغول' : 
                          `آخر ظهور: ${contact.lastSeen}`
                        }
                      />
                    </ListItem>
                  ))}
                </List>
              )}
            </Box>
          </Paper>
        </Grid>

        {/* منطقة المحادثة الرئيسية */}
        <Grid item xs={12} md={8}>
          <Paper sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
            {selectedChat ? (
              <>
                {/* رأس المحادثة */}
                <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <Box sx={{ display: 'flex', alignItems: 'center' }}>
                    <Avatar sx={{ mr: 2 }}>
                      {chatRooms.find(r => r.id === selectedChat)?.type === 'group' ? <Group /> : 
                       chatRooms.find(r => r.id === selectedChat)?.type === 'channel' ? <People /> : 
                       chatRooms.find(r => r.id === selectedChat)?.name?.charAt(0)}
                    </Avatar>
                    <Box>
                      <Typography variant="h6">
                        {chatRooms.find(r => r.id === selectedChat)?.name}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {chatRooms.find(r => r.id === selectedChat)?.type === 'direct' ? 'متصل الآن' :
                         `${chatRooms.find(r => r.id === selectedChat)?.participants} أعضاء`}
                      </Typography>
                    </Box>
                  </Box>
                  <Box>
                    <IconButton onClick={startVoiceCall} color="primary">
                      <Call />
                    </IconButton>
                    <IconButton onClick={startVideoCall} color="primary">
                      <VideoCall />
                    </IconButton>
                    <IconButton>
                      <MoreVert />
                    </IconButton>
                  </Box>
                </Box>

                {/* منطقة الرسائل */}
                <Box sx={{ flex: 1, overflow: 'auto', p: 2 }}>
                  {currentMessages.map((message) => (
                    <Box
                      key={message.id}
                      sx={{
                        display: 'flex',
                        justifyContent: message.sender === user?.id ? 'flex-end' : 'flex-start',
                        mb: 2
                      }}
                    >
                      <Card
                        sx={{
                          maxWidth: '70%',
                          bgcolor: message.sender === user?.id ? 'primary.light' : 'background.paper',
                          color: message.sender === user?.id ? 'primary.contrastText' : 'text.primary'
                        }}
                      >
                        <CardContent sx={{ pb: 1 }}>
                          <Typography variant="body2">{message.content}</Typography>
                          {message.translatedContent && (
                            <>
                              <Divider sx={{ my: 1 }} />
                              <Typography variant="caption" color="text.secondary">
                                {message.translatedContent}
                                <Translate sx={{ fontSize: 12, ml: 0.5 }} />
                              </Typography>
                            </>
                          )}
                        </CardContent>
                        <CardActions sx={{ pt: 0, justifyContent: 'space-between' }}>
                          <Typography variant="caption">
                            {message.timestamp}
                          </Typography>
                          <Box>
                            {message.status === 'sent' && '✓'}
                            {message.status === 'delivered' && '✓✓'}
                            {message.status === 'read' && '✓✓🔵'}
                          </Box>
                        </CardActions>
                      </Card>
                    </Box>
                  ))}
                  <div ref={messagesEndRef} />
                </Box>

                {/* منطقة إدخال الرسالة */}
                <Box sx={{ p: 2, borderTop: 1, borderColor: 'divider' }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <IconButton>
                      <AttachFile />
                    </IconButton>
                    <IconButton>
                      <EmojiEmotions />
                    </IconButton>
                    <TextField
                      fullWidth
                      multiline
                      maxRows={3}
                      placeholder="اكتب رسالة..."
                      value={newMessage}
                      onChange={(e) => setNewMessage(e.target.value)}
                      onKeyPress={handleKeyPress}
                      variant="outlined"
                      size="small"
                    />
                    <IconButton onClick={handleSendMessage} disabled={!newMessage.trim()}>
                      <Send color={newMessage.trim() ? 'primary' : 'disabled'} />
                    </IconButton>
                  </Box>
                </Box>
              </>
            ) : (
              <Box sx={{ 
                height: '100%', 
                display: 'flex', 
                flexDirection: 'column', 
                alignItems: 'center', 
                justifyContent: 'center',
                textAlign: 'center'
              }}>
                <Chat sx={{ fontSize: 80, color: 'text.secondary', mb: 2 }} />
                <Typography variant="h6" color="text.secondary" gutterBottom>
                  TechConnect - التواصل المتقدم
                </Typography>
                <Typography variant="body1" color="text.secondary">
                  اختر محادثة لبدء التواصل أو ابدأ محادثة جديدة
                </Typography>
                <Button variant="contained" sx={{ mt: 2 }}>
                  بدء محادثة جديدة
                </Button>
              </Box>
            )}
          </Paper>
        </Grid>
      </Grid>

      {/* مؤشر حالة الاتصال */}
      <Box sx={{ 
        position: 'fixed', 
        bottom: 16, 
        right: 16, 
        display: 'flex', 
        alignItems: 'center',
        bgcolor: isConnected ? 'success.main' : 'error.main',
        color: 'white',
        px: 2,
        py: 1,
        borderRadius: 1
      }}>
        <Typography variant="caption">
          {isConnected ? 'متصل' : 'غير متصل'}
        </Typography>
      </Box>
    </Box>
  );
};

export default TechConnectPage;