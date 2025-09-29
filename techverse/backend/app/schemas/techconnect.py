from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List, Optional
import json
import asyncio
from datetime import datetime, date

from ..database import get_db
from ..models.techconnect import (
    User, ChatRoom, Message, Call, Contact, ARVRMeeting, 
    Notification, EncryptionKey, ChatParticipant, MeetingParticipant
)
from ..schemas.techconnect import (
    UserCreate, UserResponse, UserUpdate, ChatRoomCreate, ChatRoomResponse,
    MessageCreate, MessageResponse, CallCreate, CallResponse, ContactCreate,
    ContactResponse, ARVRMeetingCreate, ARVRMeetingResponse, NotificationResponse,
    WebRTCOffer, WebRTCAnswer, ICEcandidate, UserSearch, MessageSearch,
    BulkMessageRead, CommunicationStats, PaginatedResponse, SuccessResponse,
    MessageEvent, CallEvent, MeetingEvent, UserStatusEvent
)

router = APIRouter(prefix="/techconnect", tags=["TechConnect"])

# WebSocket connection manager for real-time communication
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[int, WebSocket] = {}
        self.user_rooms: dict[int, set[int]] = {}

    async def connect(self, websocket: WebSocket, user_id: int):
        await websocket.accept()
        self.active_connections[user_id] = websocket
        self.user_rooms[user_id] = set()

    def disconnect(self, user_id: int):
        if user_id in self.active_connections:
            del self.active_connections[user_id]
        if user_id in self.user_rooms:
            del self.user_rooms[user_id]

    async def send_personal_message(self, message: str, user_id: int):
        if user_id in self.active_connections:
            await self.active_connections[user_id].send_text(message)

    async def broadcast_to_room(self, message: str, room_id: int, exclude_user_id: Optional[int] = None):
        for user_id, websocket in self.active_connections.items():
            if room_id in self.user_rooms.get(user_id, set()):
                if user_id != exclude_user_id:
                    await websocket.send_text(message)

    def add_user_to_room(self, user_id: int, room_id: int):
        if user_id not in self.user_rooms:
            self.user_rooms[user_id] = set()
        self.user_rooms[user_id].add(room_id)

    def remove_user_from_room(self, user_id: int, room_id: int):
        if user_id in self.user_rooms and room_id in self.user_rooms[user_id]:
            self.user_rooms[user_id].remove(room_id)

manager = ConnectionManager()

# User Management Endpoints
@router.post("/users/", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    # Check if user already exists
    db_user = db.query(User).filter(
        (User.email == user.email) | (User.username == user.username)
    ).first()
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already exists"
        )
    
    # Create new user (in real implementation, hash the password)
    db_user = User(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return db_user

@router.put("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    for field, value in user_update.dict(exclude_unset=True).items():
        setattr(db_user, field, value)
    
    db.commit()
    db.refresh(db_user)
    return db_user

# Chat Room Management Endpoints
@router.post("/chat-rooms/", response_model=ChatRoomResponse)
def create_chat_room(chat_room: ChatRoomCreate, db: Session = Depends(get_db)):
    db_chat_room = ChatRoom(**chat_room.dict(exclude={'participant_ids'}))
    db.add(db_chat_room)
    db.commit()
    db.refresh(db_chat_room)
    
    # Add participants
    for user_id in chat_room.participant_ids:
        participant = ChatParticipant(
            user_id=user_id,
            chat_room_id=db_chat_room.id,
            role="member" if user_id != chat_room.created_by else "owner"
        )
        db.add(participant)
    
    db.commit()
    return db_chat_room

@router.get("/chat-rooms/{room_id}", response_model=ChatRoomResponse)
def get_chat_room(room_id: int, db: Session = Depends(get_db)):
    db_chat_room = db.query(ChatRoom).filter(ChatRoom.id == room_id).first()
    if not db_chat_room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat room not found"
        )
    return db_chat_room

@router.get("/users/{user_id}/chat-rooms", response_model=List[ChatRoomResponse])
def get_user_chat_rooms(user_id: int, db: Session = Depends(get_db)):
    chat_rooms = db.query(ChatRoom).join(ChatParticipant).filter(
        ChatParticipant.user_id == user_id
    ).all()
    return chat_rooms

# Message Management Endpoints
@router.post("/messages/", response_model=MessageResponse)
def create_message(message: MessageCreate, db: Session = Depends(get_db)):
    db_message = Message(**message.dict())
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    
    # Broadcast message to chat room participants via WebSocket
    message_event = MessageEvent(
        type="message",
        message=db_message,
        chat_room_id=message.chat_room_id
    )
    
    # In real implementation, broadcast via WebSocket
    # await manager.broadcast_to_room(
    #     json.dumps(message_event.dict()),
    #     message.chat_room_id,
    #     exclude_user_id=db_message.sender_id
    # )
    
    return db_message

@router.get("/chat-rooms/{room_id}/messages", response_model=List[MessageResponse])
def get_chat_room_messages(room_id: int, limit: int = 50, offset: int = 0, db: Session = Depends(get_db)):
    messages = db.query(Message).filter(Message.chat_room_id == room_id).order_by(
        Message.sent_at.desc()
    ).offset(offset).limit(limit).all()
    return messages

@router.put("/messages/{message_id}/read")
def mark_message_as_read(message_id: int, db: Session = Depends(get_db)):
    db_message = db.query(Message).filter(Message.id == message_id).first()
    if not db_message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    db_message.read_at = datetime.utcnow()
    db.commit()
    return {"success": True, "message": "Message marked as read"}

# Call Management Endpoints
@router.post("/calls/", response_model=CallResponse)
def create_call(call: CallCreate, db: Session = Depends(get_db)):
    db_call = Call(**call.dict())
    db.add(db_call)
    db.commit()
    db.refresh(db_call)
    
    # Notify participants about the call
    call_event = CallEvent(
        type="call",
        call=db_call,
        action="initiated"
    )
    
    # In real implementation, notify via WebSocket
    # for user_id in call.participant_ids:
    #     await manager.send_personal_message(
    #         json.dumps(call_event.dict()),
    #         user_id
    #     )
    
    return db_call

@router.put("/calls/{call_id}/end")
def end_call(call_id: int, duration: int, db: Session = Depends(get_db)):
    db_call = db.query(Call).filter(Call.id == call_id).first()
    if not db_call:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Call not found"
        )
    
    db_call.status = "ended"
    db_call.duration = duration
    db_call.ended_at = datetime.utcnow()
    db.commit()
    
    # Notify participants about call end
    call_event = CallEvent(
        type="call",
        call=db_call,
        action="ended"
    )
    
    return {"success": True, "message": "Call ended successfully"}

# Contact Management Endpoints
@router.post("/contacts/", response_model=ContactResponse)
def create_contact(contact: ContactCreate, db: Session = Depends(get_db)):
    # Check if contact already exists
    db_contact = db.query(Contact).filter(
        (Contact.user_id == contact.user_id) & 
        (Contact.contact_id == contact.contact_id)
    ).first()
    
    if db_contact:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Contact already exists"
        )
    
    db_contact = Contact(**contact.dict())
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact

@router.get("/users/{user_id}/contacts", response_model=List[ContactResponse])
def get_user_contacts(user_id: int, db: Session = Depends(get_db)):
    contacts = db.query(Contact).filter(Contact.user_id == user_id).all()
    return contacts

# AR/VR Meeting Endpoints
@router.post("/meetings/", response_model=ARVRMeetingResponse)
def create_meeting(meeting: ARVRMeetingCreate, db: Session = Depends(get_db)):
    db_meeting = ARVRMeeting(**meeting.dict(exclude={'participant_ids'}))
    db.add(db_meeting)
    db.commit()
    db.refresh(db_meeting)
    
    # Add participants
    for user_id in meeting.participant_ids:
        participant = MeetingParticipant(
            meeting_id=db_meeting.id,
            user_id=user_id,
            role="participant" if user_id != meeting.host_id else "host"
        )
        db.add(participant)
    
    db.commit()
    
    # Notify participants about the meeting
    meeting_event = MeetingEvent(
        type="meeting",
        meeting=db_meeting,
        action="created"
    )
    
    return db_meeting

@router.post("/meetings/{meeting_id}/start")
def start_meeting(meeting_id: int, db: Session = Depends(get_db)):
    db_meeting = db.query(ARVRMeeting).filter(ARVRMeeting.id == meeting_id).first()
    if not db_meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    db_meeting.status = "in_progress"
    db_meeting.actual_start = datetime.utcnow()
    db.commit()
    
    return {"success": True, "message": "Meeting started"}

# Search Endpoints
@router.get("/users/search", response_model=List[UserResponse])
def search_users(query: str, limit: int = 20, offset: int = 0, db: Session = Depends(get_db)):
    users = db.query(User).filter(
        (User.username.ilike(f"%{query}%")) | 
        (User.full_name.ilike(f"%{query}%")) |
        (User.email.ilike(f"%{query}%"))
    ).offset(offset).limit(limit).all()
    return users

@router.get("/messages/search", response_model=List[MessageResponse])
def search_messages(chat_room_id: int, query: str, limit: int = 50, offset: int = 0, db: Session = Depends(get_db)):
    messages = db.query(Message).filter(
        (Message.chat_room_id == chat_room_id) &
        (Message.content.ilike(f"%{query}%"))
    ).offset(offset).limit(limit).all()
    return messages

# Statistics Endpoints
@router.get("/stats/{user_id}", response_model=CommunicationStats)
def get_communication_stats(user_id: int, db: Session = Depends(get_db)):
    # Get today's date for filtering
    today = date.today()
    
    # Calculate statistics
    total_messages = db.query(Message).filter(
        (Message.sender_id == user_id) | (Message.receiver_id == user_id)
    ).count()
    
    total_calls = db.query(Call).filter(Call.caller_id == user_id).count()
    
    total_meetings = db.query(ARVRMeeting).filter(ARVRMeeting.host_id == user_id).count()
    
    messages_today = db.query(Message).filter(
        ((Message.sender_id == user_id) | (Message.receiver_id == user_id)) &
        (Message.sent_at >= datetime.combine(today, datetime.min.time()))
    ).count()
    
    calls_today = db.query(Call).filter(
        (Call.caller_id == user_id) &
        (Call.started_at >= datetime.combine(today, datetime.min.time()))
    ).count()
    
    active_chats = db.query(ChatRoom).join(ChatParticipant).filter(
        ChatParticipant.user_id == user_id
    ).count()
    
    return CommunicationStats(
        total_messages=total_messages,
        total_calls=total_calls,
        total_meetings=total_meetings,
        messages_today=messages_today,
        calls_today=calls_today,
        active_chats=active_chats
    )

# WebSocket Endpoints for Real-time Communication
@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    await manager.connect(websocket, user_id)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle different types of real-time events
            event_data = json.loads(data)
            
            if event_data.get("type") == "message":
                # Handle new message
                pass
            elif event_data.get("type") == "call_offer":
                # Handle WebRTC call offer
                pass
            elif event_data.get("type") == "call_answer":
                # Handle WebRTC call answer
                pass
            elif event_data.get("type") == "ice_candidate":
                # Handle ICE candidate
                pass
            elif event_data.get("type") == "join_room":
                # Handle joining a chat room
                room_id = event_data.get("room_id")
                manager.add_user_to_room(user_id, room_id)
            
    except WebSocketDisconnect:
        manager.disconnect(user_id)

# Translation Endpoint (Integration with translation service)
@router.post("/messages/{message_id}/translate")
def translate_message(message_id: int, target_language: str, db: Session = Depends(get_db)):
    db_message = db.query(Message).filter(Message.id == message_id).first()
    if not db_message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    # In real implementation, integrate with translation service
    # For now, return a mock translation
    translated_text = f"[Translated to {target_language}] {db_message.content}"
    
    return {
        "original_text": db_message.content,
        "translated_text": translated_text,
        "source_language": "auto",
        "target_language": target_language,
        "confidence_score": 0.95
    }

# Notification Endpoints
@router.get("/users/{user_id}/notifications", response_model=List[NotificationResponse])
def get_user_notifications(user_id: int, unread_only: bool = False, db: Session = Depends(get_db)):
    query = db.query(Notification).filter(Notification.user_id == user_id)
    
    if unread_only:
        query = query.filter(Notification.is_read == False)
    
    notifications = query.order_by(Notification.created_at.desc()).all()
    return notifications

@router.put("/notifications/{notification_id}/read")
def mark_notification_as_read(notification_id: int, db: Session = Depends(get_db)):
    db_notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not db_notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )
    
    db_notification.is_read = True
    db.commit()
    return {"success": True, "message": "Notification marked as read"}