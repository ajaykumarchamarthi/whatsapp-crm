from database import db_depedency
from models.dbmodels import Lead, Message

# Get lead -> If not lead with mobile number created and return lead
def get_or_create_lead(db: db_depedency, mobile_number: str, name: str = None):
    lead = db.query(Lead).filter_by(mobile_number = mobile_number).first()
    
    if lead:
        return lead
    
    lead = Lead(mobile_number = mobile_number, name = name)
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead

# Save message to the db
def save_message(db: db_depedency, lead_id, direction, msg_type, content, wa_msg_id, status="sent"):
    msg = Message(lead_id = lead_id, direction = direction, message_type = msg_type, content = content, whatsapp_message_id = wa_msg_id, status = status)
    db.add(msg)
    db.commit()
    return msg

# Update Message Status -> sent, delivered, read and failed
def update_message_status(db: db_depedency, wa_msg_id: str, new_status: str):
    msg = db.query(Message).filter_by(whatsapp_message_id = wa_msg_id).first()

    if msg:
        msg.status = new_status
        db.commit()
        return True
    
    return False

# Handle incoming messages and insert into the db
def handle_incoming(messages, contacts, db: db_depedency):
    customer_number = contacts[0]["wa_id"]
    customer_name = contacts[0]["profile"].get("name")

    # Lead
    lead = get_or_create_lead(db, customer_number, customer_name)

    for msg in messages:
        wa_id = msg["id"]
        msg_type = msg["type"]

        if msg_type == "text":
            content = msg["text"]["body"]
        else:
            content = str(msg)

        # Save inbound message
        save_message(db, lead_id = lead.id, direction = "inbound", msg_type = msg_type, content = content, wa_msg_id = wa_id)

def handle_status(status_list, db: db_depedency):
    for status in status_list:
        wa_id = status["id"]
        new_status = status["status"] # sent / delivered / read

        print("Status Update:", wa_id, new_status)
        
        update_message_status(db, wa_id, new_status)
