import streamlit as st
import sqlite3
import pandas as pd
from datetime import date, datetime, timedelta
import matplotlib.pyplot as plt
import numpy as np
import io
import base64

# ---------------------- DATABASE CONNECTION ----------------------
conn = sqlite3.connect("library_db.sqlite", check_same_thread=False)
cur = conn.cursor()

# ---------------------- DATABASE SETUP ----------------------
# Create tables if they don't exist
cur.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        author TEXT,
        year INTEGER,
        genre TEXT,
        language TEXT,
        nationality TEXT,
        publisher TEXT,
        age_group TEXT,
        format TEXT,
        available INTEGER DEFAULT 1,
        total_borrowed INTEGER DEFAULT 0,
        cover_url TEXT
    )
""")

cur.execute("""
    CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        phone TEXT,
        join_date TEXT,
        total_borrowed INTEGER DEFAULT 0
    )
""")

cur.execute("""
    CREATE TABLE IF NOT EXISTS borrow (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER,
        member_id INTEGER,
        borrow_date TEXT,
        return_date TEXT,
        actual_return_date TEXT,
        fine REAL DEFAULT 0,
        FOREIGN KEY (book_id) REFERENCES books(id),
        FOREIGN KEY (member_id) REFERENCES members(id)
    )
""")

conn.commit()

# ---------------------- PAGE CONFIGURATION ----------------------
st.set_page_config(
    page_title="Library Management System Pro", 
    page_icon="📚", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------- HELPER FUNCTIONS ----------------------
def calculate_fine(return_date, actual_return_date):
    """Calculate fine for overdue books - $2 per day"""
    expected = datetime.strptime(return_date, '%Y-%m-%d')
    actual = datetime.strptime(actual_return_date, '%Y-%m-%d')
    days_overdue = (actual - expected).days
    if days_overdue > 0:
        return days_overdue * 2.0
    return 0.0

def get_overdue_books():
    """Get list of overdue books"""
    cur.execute("""
        SELECT b.id, bk.title, m.name, b.return_date, 
               julianday('now') - julianday(b.return_date) as days_overdue
        FROM borrow b
        JOIN books bk ON b.book_id = bk.id
        JOIN members m ON b.member_id = m.id
        WHERE b.actual_return_date IS NULL 
        AND date(b.return_date) < date('now')
    """)
    return cur.fetchall()

def export_to_csv(dataframe, filename):
    """Convert dataframe to CSV for download"""
    csv = dataframe.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'<a href="data:file/csv;base64,{b64}" download="{filename}">📥 Download CSV</a>'
    return href

# ---------------------- ADVANCED CUSTOM STYLING ----------------------
st.markdown("""
    <style>
    /* Import Modern Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main Background with Gradient */
    .main {
        background: linear-gradient(135deg, #c94b4b 0%, #4b134f 100%);
        padding: 0;
    }
    
    /* Content Container */
    .block-container {
        padding: 2rem 3rem;
        background: #ffffff;
        border-radius: 20px;
        margin: 2rem auto;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.4);
    }
    
    /* Headers with Gradient Text */
    h1 {
        background: linear-gradient(135deg, #d97706 0%, #dc2626 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 700;
        font-size: 3rem !important;
        margin-bottom: 0.5rem;
        letter-spacing: -1px;
    }
    
    h2 {
        color: #1a202c;
        font-weight: 600;
        font-size: 1.8rem !important;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    
    h3 {
        color: #2d3748;
        font-weight: 500;
        font-size: 1.3rem !important;
    }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #7c2d12 0%, #431407 100%);
    }
    
    [data-testid="stSidebar"] * {
        color: #fef3c7 !important;
    }
    
    [data-testid="stSidebar"] h1 {
        background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* Sidebar Radio Buttons */
    .stRadio > label {
        font-weight: 600;
        font-size: 1.1rem;
        margin-bottom: 1rem;
    }
    
    .stRadio > div {
        background: rgba(255, 255, 255, 0.05);
        padding: 1rem;
        border-radius: 15px;
    }
    
    /* Primary Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #ea580c 0%, #dc2626 100%);
        color: white !important;
        border: none;
        border-radius: 12px;
        padding: 12px 32px;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(234, 88, 12, 0.4);
        width: 100%;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #c2410c 0%, #b91c1c 100%);
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(234, 88, 12, 0.6);
    }
    
    /* Input Fields */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > div,
    .stDateInput > div > div > input {
        border-radius: 10px;
        border: 2px solid #e2e8f0;
        padding: 10px 15px;
        transition: all 0.3s ease;
        background: white;
    }
    
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus {
        border-color: #ea580c;
        box-shadow: 0 0 0 3px rgba(234, 88, 12, 0.1);
    }
    
    /* DataFrames */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    /* Metric Cards */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #dc2626;
    }
    
    /* Custom Card Styling */
    .custom-card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
        border-left: 4px solid #ea580c;
        margin: 1rem 0;
        transition: all 0.3s ease;
    }
    
    .custom-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 15px rgba(234, 88, 12, 0.2);
    }
    
    .custom-card h3 {
        color: #c2410c;
        margin-bottom: 0.5rem;
    }
    
    .custom-card p {
        color: #4b5563;
        margin: 0;
    }
    
    .warning-card {
        background: #fff5f5;
        border-left: 4px solid #e53e3e;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    
    .success-card {
        background: #f0fff4;
        border-left: 4px solid #48bb78;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    
    /* Divider */
    hr {
        margin: 2rem 0;
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent, #ea580c, transparent);
    }
    
    /* Download Link Styling */
    a {
        color: #ea580c;
        text-decoration: none;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    a:hover {
        color: #c2410c;
        text-decoration: underline;
    }
    
    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    </style>
""", unsafe_allow_html=True)

# ---------------------- SIDEBAR NAVIGATION ----------------------
st.sidebar.markdown("# 📚 Library System Pro")
st.sidebar.markdown("---")

menu = st.sidebar.radio(
    "Navigate to:",
    [
        "🏠 Dashboard",
        "📖 View Books",
        "➕ Add Book",
        "👥 Manage Members",
        "📦 Borrow Book",
        "🔙 Return Book",
        "⚠️ Overdue Books",
        "📊 Advanced Analytics",
        "🏆 Leaderboards",
        "💾 Data Management"
    ]
)

st.sidebar.markdown("---")
st.sidebar.markdown(f"**📅 Today:** {date.today().strftime('%B %d, %Y')}")

# Show overdue count in sidebar
overdue = get_overdue_books()
if overdue:
    st.sidebar.markdown("---")
    st.sidebar.error(f"⚠️ **{len(overdue)} Overdue Books!**")

# ---------------------- DASHBOARD ----------------------
if menu == "🏠 Dashboard":
    st.title("📘 Library Management System Pro")
    st.markdown("### 🎯 Your Complete Book Management Solution")
    
    # Metrics Row
    col1, col2, col3, col4 = st.columns(4)
    
    # Total Books
    cur.execute("SELECT COUNT(*) FROM books")
    total_books = cur.fetchone()[0]
    
    # Available Books
    cur.execute("SELECT COUNT(*) FROM books WHERE available = 1")
    available_books = cur.fetchone()[0]
    
    # Total Members
    cur.execute("SELECT COUNT(*) FROM members")
    total_members = cur.fetchone()[0]
    
    # Currently Borrowed
    borrowed_books = total_books - available_books
    
    with col1:
        st.metric("📚 Total Books", total_books, delta="In Collection")
    with col2:
        st.metric("✅ Available", available_books, delta=f"{(available_books/total_books*100):.0f}%" if total_books > 0 else "0%")
    with col3:
        st.metric("👥 Members", total_members, delta="Registered")
    with col4:
        st.metric("📖 Borrowed", borrowed_books, delta="Currently Out")
    
    st.markdown("---")
    
    # Overdue Alert
    if overdue:
        st.markdown("### ⚠️ Urgent: Overdue Books")
        for item in overdue[:5]:  # Show top 5
            days = int(item[4])
            st.markdown(f"""
            <div class="warning-card">
                <strong>📕 {item[1]}</strong><br>
                Borrowed by: {item[2]}<br>
                <span style="color: #e53e3e;">⏰ {days} days overdue | Fine: ${days * 2}</span>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Quick Actions
    st.markdown("### ⚡ Quick Actions")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="custom-card">
            <h3>📖 Browse Collection</h3>
            <p>View all books with advanced search and filters.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="custom-card">
            <h3>👥 Manage Members</h3>
            <p>View, add, edit members and their borrowing history.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="custom-card">
            <h3>📊 View Analytics</h3>
            <p>Check statistics, trends, and generate reports.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Recent Activity
    st.markdown("---")
    st.markdown("### 📋 Recent Activity")
    cur.execute("""
        SELECT bk.title, m.name, b.borrow_date, b.return_date
        FROM borrow b
        JOIN books bk ON b.book_id = bk.id
        JOIN members m ON b.member_id = m.id
        WHERE b.actual_return_date IS NULL
        ORDER BY b.borrow_date DESC
        LIMIT 5
    """)
    recent = cur.fetchall()
    
    if recent:
        for item in recent:
            st.markdown(f"""
            <div class="success-card">
                <strong>📚 {item[0]}</strong><br>
                Borrowed by: {item[1]} on {item[2]}<br>
                Due: {item[3]}
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No recent borrowing activity.")

# ---------------------- VIEW BOOKS ----------------------
elif menu == "📖 View Books":
    st.title("📖 Book Collection")
    st.markdown("### Browse and search the library collection")
    
    # Advanced Search and Filter
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        search_term = st.text_input("🔍 Search by title, author, or publisher", placeholder="Enter search term...")
    with col2:
        filter_available = st.selectbox("📌 Availability", ["All Books", "Available Only", "Borrowed Only"])
    with col3:
        filter_genre = st.selectbox("🎭 Genre", ["All Genres"] + [
            "Fiction", "Mystery", "Science Fiction", "Fantasy", "Romance",
            "Non-Fiction", "Educational", "Children", "History", "Other"
        ])
    
    col1, col2, col3 = st.columns(3)
    with col1:
        filter_language = st.text_input("🌐 Language", placeholder="e.g., English")
    with col2:
        filter_age = st.selectbox("👶 Age Group", ["All Ages", "Kids", "Teens", "Adults"])
    with col3:
        sort_by = st.selectbox("🔄 Sort by", ["Title A-Z", "Title Z-A", "Year (Newest)", "Year (Oldest)", "Most Borrowed"])
    
    # Build query
    query = "SELECT * FROM books WHERE 1=1"
    params = []
    
    if search_term:
        query += " AND (title LIKE ? OR author LIKE ? OR publisher LIKE ?)"
        params.extend([f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"])
    
    if filter_available == "Available Only":
        query += " AND available = 1"
    elif filter_available == "Borrowed Only":
        query += " AND available = 0"
    
    if filter_genre != "All Genres":
        query += " AND genre = ?"
        params.append(filter_genre)
    
    if filter_language:
        query += " AND language LIKE ?"
        params.append(f"%{filter_language}%")
    
    if filter_age != "All Ages":
        query += " AND age_group = ?"
        params.append(filter_age)
    
    # Add sorting
    if sort_by == "Title A-Z":
        query += " ORDER BY title ASC"
    elif sort_by == "Title Z-A":
        query += " ORDER BY title DESC"
    elif sort_by == "Year (Newest)":
        query += " ORDER BY year DESC"
    elif sort_by == "Year (Oldest)":
        query += " ORDER BY year ASC"
    elif sort_by == "Most Borrowed":
        query += " ORDER BY total_borrowed DESC"
    
    cur.execute(query, params)
    df_books = pd.DataFrame(cur.fetchall(), columns=[desc[0] for desc in cur.description])
    
    if not df_books.empty:
        st.markdown(f"**📊 Showing {len(df_books)} book(s)**")
        
        # Add status column
        df_books['Status'] = df_books['available'].apply(lambda x: '✅ Available' if x == 1 else '❌ Borrowed')
        
        # Display dataframe
        st.dataframe(df_books, use_container_width=True, height=400)
        
        # Export option
        st.markdown(export_to_csv(df_books, "library_books.csv"), unsafe_allow_html=True)
    else:
        st.warning("⚠️ No books found matching your criteria.")

# ---------------------- ADD BOOK ----------------------
elif menu == "➕ Add Book":
    st.title("➕ Add New Book")
    st.markdown("### Add a new book to the library collection")
    
    with st.form("add_book_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            title = st.text_input("📕 Book Title *", placeholder="Enter book title")
            author = st.text_input("✍️ Author Name *", placeholder="Enter author name")
            publisher = st.text_input("🏢 Publisher", placeholder="Enter publisher name")
            year = st.number_input("📅 Year of Publication", min_value=1900, max_value=2025, value=2023)
            cover_url = st.text_input("🖼️ Cover Image URL (optional)", placeholder="https://example.com/cover.jpg")
        
        with col2:
            genre = st.selectbox("🎭 Genre", [
                "Fiction", "Mystery", "Science Fiction", "Fantasy", "Romance",
                "Non-Fiction", "Educational", "Children", "History", "Other"
            ])
            if genre == "Other":
                genre = st.text_input("Enter custom genre:", placeholder="Specify genre")
            
            language = st.text_input("🌐 Language", placeholder="e.g., English, Hindi, Spanish")
            nationality = st.text_input("🌍 Author Nationality", placeholder="e.g., American, Indian")
            age_group = st.selectbox("👶 Recommended Age Group", ["Kids", "Teens", "Adults"])
            book_format = st.selectbox("📦 Book Format", ["Paperback", "Hardcover", "E-Book"])
        
        st.markdown("---")
        submit_button = st.form_submit_button("✨ Add Book to Library", use_container_width=True)
        
        if submit_button:
            if title and author:
                cur.execute("""
                    INSERT INTO books (title, author, year, genre, language, nationality, publisher, age_group, format, available, cover_url)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
                """, (title, author, year, genre, language, nationality, publisher, age_group, book_format, cover_url))
                conn.commit()
                st.success("✅ Book added successfully to the library!")
                st.balloons()
            else:
                st.error("❌ Please fill in at least the Title and Author fields.")

# ---------------------- MANAGE MEMBERS ----------------------
elif menu == "👥 Manage Members":
    st.title("👥 Member Management")
    st.markdown("### Register and manage library members")
    
    tab1, tab2 = st.tabs(["📋 View Members", "➕ Add New Member"])
    
    with tab1:
        st.markdown("### All Registered Members")
        
        # Search members
        search_member = st.text_input("🔍 Search by name or email", placeholder="Enter name or email...")
        
        query = "SELECT * FROM members WHERE 1=1"
        params = []
        
        if search_member:
            query += " AND (name LIKE ? OR email LIKE ?)"
            params.extend([f"%{search_member}%", f"%{search_member}%"])
        
        cur.execute(query, params)
        df_members = pd.DataFrame(cur.fetchall(), columns=[desc[0] for desc in cur.description])
        
        if not df_members.empty:
            st.dataframe(df_members, use_container_width=True, height=300)
            
            # Member details view
            st.markdown("---")
            st.markdown("### 📊 Member Details & History")
            
            member_id = st.selectbox("Select a member to view details:", 
                                    options=df_members['id'].tolist(),
                                    format_func=lambda x: df_members[df_members['id']==x]['name'].values[0])
            
            if member_id:
                # Get member borrowing history
                cur.execute("""
                    SELECT bk.title, b.borrow_date, b.return_date, b.actual_return_date, b.fine
                    FROM borrow b
                    JOIN books bk ON b.book_id = bk.id
                    WHERE b.member_id = ?
                    ORDER BY b.borrow_date DESC
                """, (member_id,))
                
                history = cur.fetchall()
                
                if history:
                    df_history = pd.DataFrame(history, columns=['Book', 'Borrowed', 'Due Date', 'Returned', 'Fine'])
                    st.dataframe(df_history, use_container_width=True)
                    
                    # Calculate total fines
                    total_fines = sum([h[4] for h in history if h[4]])
                    if total_fines > 0:
                        st.error(f"💰 Total Fines: ${total_fines:.2f}")
                else:
                    st.info("No borrowing history for this member.")
        else:
            st.info("No members found.")
    
    with tab2:
        st.markdown("### Register New Member")
        
        with st.form("add_member_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("👤 Member Name *", placeholder="Enter full name")
                email = st.text_input("📧 Email Address *", placeholder="member@example.com")
            
            with col2:
                phone = st.text_input("📱 Phone Number *", placeholder="+1 234 567 8900")
                join_date = st.date_input("📅 Membership Date", date.today())
            
            st.markdown("---")
            submit_button = st.form_submit_button("✨ Register Member", use_container_width=True)
            
            if submit_button:
                if name and email and phone:
                    cur.execute("INSERT INTO members (name, email, phone, join_date) VALUES (?, ?, ?, ?)", 
                              (name, email, phone, str(join_date)))
                    conn.commit()
                    st.success("✅ Member registered successfully!")
                    st.balloons()
                else:
                    st.error("❌ Please fill in all required fields.")

# ---------------------- BORROW BOOK ----------------------
elif menu == "📦 Borrow Book":
    st.title("📦 Borrow a Book")
    st.markdown("### Issue a book to a registered member")
    
    cur.execute("SELECT id, title, author FROM books WHERE available = 1")
    books = cur.fetchall()
    cur.execute("SELECT id, name, email FROM members")
    members = cur.fetchall()

    if books and members:
        with st.form("borrow_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                book_choice = st.selectbox("📚 Select Book:", [f"{b[0]} - {b[1]} by {b[2]}" for b in books])
                borrow_date = st.date_input("📅 Borrow Date", date.today())
            
            with col2:
                member_choice = st.selectbox("👤 Select Member:", [f"{m[0]} - {m[1]} ({m[2]})" for m in members])
                return_date = st.date_input("🔜 Expected Return Date", date.today() + timedelta(days=14))
            
            st.markdown("---")
            submit_button = st.form_submit_button("📤 Issue Book", use_container_width=True)
            
            if submit_button:
                book_id = int(book_choice.split(" - ")[0])
                member_id = int(member_choice.split(" - ")[0])
                
                cur.execute("INSERT INTO borrow (book_id, member_id, borrow_date, return_date) VALUES (?, ?, ?, ?)",
                            (book_id, member_id, str(borrow_date), str(return_date)))
                cur.execute("UPDATE books SET available = 0, total_borrowed = total_borrowed + 1 WHERE id = ?", (book_id,))
                cur.execute("UPDATE members SET total_borrowed = total_borrowed + 1 WHERE id = ?", (member_id,))
                conn.commit()
                st.success("✅ Book borrowed successfully!")
                st.balloons()
    else:
        st.warning("⚠️ No available books or members found! Please add books and register members first.")

# ---------------------- RETURN BOOK ----------------------
elif menu == "🔙 Return Book":
    st.title("🔙 Return a Book")
    st.markdown("### Process book returns from members")
    
    cur.execute("""
        SELECT bk.id, bk.title, bk.author, m.name, b.borrow_date, b.return_date
        FROM borrow b
        JOIN books bk ON b.book_id = bk.id
        JOIN members m ON b.member_id = m.id
        WHERE b.actual_return_date IS NULL
    """)
    borrowed = cur.fetchall()

    if borrowed:
        st.markdown(f"**📊 Currently {len(borrowed)} book(s) are borrowed**")
        
        for b in borrowed:
            with st.expander(f"📖 {b[1]} by {b[2]}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"**👤 Borrowed by:** {b[3]}")
                with col2:
                    st.write(f"**📅 Borrowed on:** {b[4]}")
                with col3:
                    expected = datetime.strptime(b[5], '%Y-%m-%d')
                    days_left = (expected - datetime.now()).days
                    
                    if days_left < 0:
                        st.error(f"**⏰ OVERDUE by {abs(days_left)} days!**")
                    elif days_left == 0:
                        st.warning(f"**🔜 Due TODAY**")
                    else:
                        st.info(f"**🔜 Due in {days_left} days** ({b[5]})")
                
                actual_return = st.date_input(f"Return Date", date.today(), key=f"return_date_{b[0]}")
                
                if st.button(f"✅ Process Return", key=f"return_{b[0]}"):
                    fine = calculate_fine(b[5], str(actual_return))
                    
                    cur.execute("UPDATE books SET available = 1 WHERE id = ?", (b[0],))
                    cur.execute("""
                        UPDATE borrow 
                        SET actual_return_date = ?, fine = ? 
                        WHERE book_id = ? AND actual_return_date IS NULL
                    """, (str(actual_return), fine, b[0]))
                    conn.commit()
                    
                    if fine > 0:
                        st.warning(f"⚠️ Book returned with a fine of ${fine:.2f}")
                    else:
                        st.success("✅ Book returned successfully!")
                    st.balloons()
                    st.rerun()
    else:
        st.info("📚 All books are currently available in the library.")

# ---------------------- OVERDUE BOOKS ----------------------
elif menu == "⚠️ Overdue Books":
    st.title("⚠️ Overdue Books Management")
    st.markdown("### Track and manage overdue books")
    
    overdue = get_overdue_books()
    
    if overdue:
        st.error(f"**{len(overdue)} book(s) are currently overdue!**")
        
        # Create dataframe
        df_overdue = pd.DataFrame(overdue, columns=['ID', 'Book Title', 'Borrowed By', 'Due Date', 'Days Overdue'])
        df_overdue['Days Overdue'] = df_overdue['Days Overdue'].astype(int)
        df_overdue['Fine ($)'] = df_overdue['Days Overdue'] * 2
        
        # Display overdue books
        st.dataframe(df_overdue[['Book Title', 'Borrowed By', 'Due Date', 'Days Overdue', 'Fine ($)']], 
                    use_container_width=True)
        
        # Total fines
        total_fines = df_overdue['Fine ($)'].sum()
        st.metric("💰 Total Outstanding Fines", f"${total_fines:.2f}")
        
        # Export option
        st.markdown("---")
        st.markdown(export_to_csv(df_overdue, "overdue_books.csv"), unsafe_allow_html=True)
        
    else:
        st.success("🎉 No overdue books! All members are on time.")

# ---------------------- ADVANCED ANALYTICS ----------------------
elif menu == "📊 Advanced Analytics":
    st.title("📊 Advanced Analytics Dashboard")
    st.markdown("### Comprehensive library insights and trends")
    
    # Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    cur.execute("SELECT COUNT(*) FROM books")
    total_books = cur.fetchone()[0]
    
    cur.execute("SELECT COUNT(DISTINCT author) FROM books")
    unique_authors = cur.fetchone()[0]
    
    cur.execute("SELECT COUNT(DISTINCT genre) FROM books")
    unique_genres = cur.fetchone()[0]
    
    cur.execute("SELECT COUNT(*) FROM members")
    total_members = cur.fetchone()[0]
    
    with col1:
        st.metric("📚 Total Books", total_books)
    with col2:
        st.metric("✍️ Unique Authors", unique_authors)
    with col3:
        st.metric("🎭 Genres", unique_genres)
    with col4:
        st.metric("👥 Members", total_members)
    
    st.markdown("---")
    
    # Charts Row 1
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📊 Books by Genre")
        cur.execute("SELECT genre, COUNT(*) as count FROM books GROUP BY genre")
        genre_data = cur.fetchall()
        
        if genre_data:
            df_genre = pd.DataFrame(genre_data, columns=["Genre", "Count"])
            
            fig, ax = plt.subplots(figsize=(8, 6))
            colors = plt.cm.Oranges(np.linspace(0.4, 0.9, len(df_genre)))
            wedges, texts, autotexts = ax.pie(
                df_genre['Count'], 
                labels=df_genre['Genre'], 
                autopct='%1.1f%%',
                startangle=90,
                colors=colors,
                textprops={'fontsize': 10, 'weight': 'bold'}
            )
            ax.set_title("Distribution by Genre", fontsize=14, weight='bold', pad=20)
            
            for autotext in autotexts:
                autotext.set_color('white')
            
            plt.tight_layout()
            st.pyplot(fig)
        else:
            st.info("No data available")
    
    with col2:
        st.markdown("### 📈 Books by Year")
        cur.execute("SELECT year, COUNT(*) as count FROM books GROUP BY year ORDER BY year")
        year_data = cur.fetchall()
        
        if year_data:
            df_year = pd.DataFrame(year_data, columns=["Year", "Count"])
            
            fig, ax = plt.subplots(figsize=(8, 6))
            bars = ax.bar(df_year['Year'], df_year['Count'], 
                         color=plt.cm.Reds(np.linspace(0.4, 0.9, len(df_year))),
                         edgecolor='white', linewidth=1.5)
            
            ax.set_xlabel('Year', fontsize=12, weight='bold')
            ax.set_ylabel('Number of Books', fontsize=12, weight='bold')
            ax.set_title('Books Published by Year', fontsize=14, weight='bold', pad=20)
            ax.grid(axis='y', alpha=0.3, linestyle='--')
            
            plt.tight_layout()
            st.pyplot(fig)
        else:
            st.info("No data available")
    
    st.markdown("---")
    
    # Charts Row 2
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📚 Most Borrowed Books")
        cur.execute("""
            SELECT title, author, total_borrowed 
            FROM books 
            WHERE total_borrowed > 0 
            ORDER BY total_borrowed DESC 
            LIMIT 10
        """)
        popular_books = cur.fetchall()
        
        if popular_books:
            df_popular = pd.DataFrame(popular_books, columns=['Title', 'Author', 'Times Borrowed'])
            
            fig, ax = plt.subplots(figsize=(8, 6))
            bars = ax.barh(range(len(df_popular)), df_popular['Times Borrowed'],
                          color=plt.cm.Oranges(np.linspace(0.4, 0.9, len(df_popular))))
            ax.set_yticks(range(len(df_popular)))
            ax.set_yticklabels([f"{row['Title'][:30]}..." if len(row['Title']) > 30 else row['Title'] 
                               for idx, row in df_popular.iterrows()])
            ax.set_xlabel('Times Borrowed', fontsize=11, weight='bold')
            ax.set_title('Top 10 Most Popular Books', fontsize=13, weight='bold', pad=15)
            ax.grid(axis='x', alpha=0.3, linestyle='--')
            
            plt.tight_layout()
            st.pyplot(fig)
        else:
            st.info("No borrowing data available yet")
    
    with col2:
        st.markdown("### 📖 Books by Format")
        cur.execute("SELECT format, COUNT(*) as count FROM books GROUP BY format")
        format_data = cur.fetchall()
        
        if format_data:
            df_format = pd.DataFrame(format_data, columns=["Format", "Count"])
            
            fig, ax = plt.subplots(figsize=(8, 6))
            colors = ['#ea580c', '#f97316', '#fb923c']
            bars = ax.bar(df_format['Format'], df_format['Count'], 
                         color=colors[:len(df_format)],
                         edgecolor='white', linewidth=2)
            
            ax.set_ylabel('Number of Books', fontsize=12, weight='bold')
            ax.set_title('Book Distribution by Format', fontsize=14, weight='bold', pad=20)
            ax.grid(axis='y', alpha=0.3, linestyle='--')
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height)}',
                       ha='center', va='bottom', fontsize=11, weight='bold')
            
            plt.tight_layout()
            st.pyplot(fig)
        else:
            st.info("No data available")
    
    # Additional Stats
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 🌐 Top Languages")
        cur.execute("SELECT language, COUNT(*) as count FROM books GROUP BY language ORDER BY count DESC LIMIT 5")
        lang_data = cur.fetchall()
        if lang_data:
            df_lang = pd.DataFrame(lang_data, columns=["Language", "Count"])
            st.dataframe(df_lang, use_container_width=True, hide_index=True)
    
    with col2:
        st.markdown("### ✍️ Top Authors")
        cur.execute("SELECT author, COUNT(*) as count FROM books GROUP BY author ORDER BY count DESC LIMIT 5")
        author_data = cur.fetchall()
        if author_data:
            df_author = pd.DataFrame(author_data, columns=["Author", "Books"])
            st.dataframe(df_author, use_container_width=True, hide_index=True)
    
    with col3:
        st.markdown("### 📚 Never Borrowed")
        cur.execute("SELECT COUNT(*) FROM books WHERE total_borrowed = 0")
        never_borrowed = cur.fetchone()[0]
        st.metric("Dead Stock", never_borrowed, delta=f"{(never_borrowed/total_books*100):.1f}% of collection" if total_books > 0 else "0%")
        
        if never_borrowed > 0:
            with st.expander("View books"):
                cur.execute("SELECT title, author FROM books WHERE total_borrowed = 0 LIMIT 10")
                dead_stock = cur.fetchall()
                for book in dead_stock:
                    st.write(f"📕 {book[0]} by {book[1]}")

# ---------------------- LEADERBOARDS ----------------------
elif menu == "🏆 Leaderboards":
    st.title("🏆 Library Leaderboards")
    st.markdown("### Top performers and rankings")
    
    tab1, tab2, tab3 = st.tabs(["👥 Most Active Members", "📚 Most Popular Books", "✍️ Popular Authors"])
    
    with tab1:
        st.markdown("### 👥 Most Active Members")
        cur.execute("""
            SELECT m.name, m.email, m.total_borrowed, COUNT(b.id) as current_borrowed
            FROM members m
            LEFT JOIN borrow b ON m.id = b.member_id AND b.actual_return_date IS NULL
            GROUP BY m.id
            ORDER BY m.total_borrowed DESC
            LIMIT 10
        """)
        top_members = cur.fetchall()
        
        if top_members:
            for idx, member in enumerate(top_members, 1):
                medal = "🥇" if idx == 1 else "🥈" if idx == 2 else "🥉" if idx == 3 else f"{idx}."
                st.markdown(f"""
                <div class="custom-card">
                    <h3>{medal} {member[0]}</h3>
                    <p>📧 {member[1]}<br>
                    📚 Total Books Borrowed: <strong>{member[2]}</strong><br>
                    📖 Currently Borrowed: <strong>{member[3]}</strong></p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No member activity yet")
    
    with tab2:
        st.markdown("### 📚 Most Popular Books")
        cur.execute("""
            SELECT title, author, genre, total_borrowed, available
            FROM books
            WHERE total_borrowed > 0
            ORDER BY total_borrowed DESC
            LIMIT 10
        """)
        top_books = cur.fetchall()
        
        if top_books:
            for idx, book in enumerate(top_books, 1):
                medal = "🥇" if idx == 1 else "🥈" if idx == 2 else "🥉" if idx == 3 else f"{idx}."
                status = "✅ Available" if book[4] == 1 else "❌ Borrowed"
                st.markdown(f"""
                <div class="custom-card">
                    <h3>{medal} {book[0]}</h3>
                    <p>✍️ by {book[1]}<br>
                    🎭 Genre: {book[2]}<br>
                    📊 Times Borrowed: <strong>{book[3]}</strong><br>
                    Status: {status}</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No borrowing data available")
    
    with tab3:
        st.markdown("### ✍️ Most Popular Authors")
        cur.execute("""
            SELECT author, COUNT(*) as books_count, SUM(total_borrowed) as total_borrowed
            FROM books
            GROUP BY author
            ORDER BY total_borrowed DESC
            LIMIT 10
        """)
        top_authors = cur.fetchall()
        
        if top_authors:
            for idx, author in enumerate(top_authors, 1):
                medal = "🥇" if idx == 1 else "🥈" if idx == 2 else "🥉" if idx == 3 else f"{idx}."
                st.markdown(f"""
                <div class="custom-card">
                    <h3>{medal} {author[0]}</h3>
                    <p>📚 Books in Library: <strong>{author[1]}</strong><br>
                    📊 Total Borrows: <strong>{author[2]}</strong></p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No data available")

# ---------------------- DATA MANAGEMENT ----------------------
elif menu == "💾 Data Management":
    st.title("💾 Data Management")
    st.markdown("### Import, export, and backup library data")
    
    tab1, tab2, tab3 = st.tabs(["📤 Export Data", "📥 Import Books", "🗂️ Database Info"])
    
    with tab1:
        st.markdown("### 📤 Export Library Data")
        st.write("Download your library data in CSV format")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📚 Export All Books", use_container_width=True):
                cur.execute("SELECT * FROM books")
                df = pd.DataFrame(cur.fetchall(), columns=[desc[0] for desc in cur.description])
                if not df.empty:
                    st.markdown(export_to_csv(df, f"books_export_{date.today()}.csv"), unsafe_allow_html=True)
                    st.success("✅ Ready to download!")
                else:
                    st.warning("No books to export")
        
        with col2:
            if st.button("👥 Export All Members", use_container_width=True):
                cur.execute("SELECT * FROM members")
                df = pd.DataFrame(cur.fetchall(), columns=[desc[0] for desc in cur.description])
                if not df.empty:
                    st.markdown(export_to_csv(df, f"members_export_{date.today()}.csv"), unsafe_allow_html=True)
                    st.success("✅ Ready to download!")
                else:
                    st.warning("No members to export")
        
        st.markdown("---")
        
        if st.button("📋 Export Borrowing History", use_container_width=True):
            cur.execute("""
                SELECT b.id, bk.title, m.name, b.borrow_date, b.return_date, b.actual_return_date, b.fine
                FROM borrow b
                JOIN books bk ON b.book_id = bk.id
                JOIN members m ON b.member_id = m.id
            """)
            df = pd.DataFrame(cur.fetchall(), columns=['ID', 'Book', 'Member', 'Borrow Date', 'Due Date', 'Return Date', 'Fine'])
            if not df.empty:
                st.markdown(export_to_csv(df, f"borrowing_history_{date.today()}.csv"), unsafe_allow_html=True)
                st.success("✅ Ready to download!")
            else:
                st.warning("No borrowing history to export")
    
    with tab2:
        st.markdown("### 📥 Import Books from CSV")
        st.write("Upload a CSV file with book data. Required columns: title, author")
        
        uploaded_file = st.file_uploader("Choose a CSV file", type=['csv'])
        
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                st.write("Preview of uploaded data:")
                st.dataframe(df.head(), use_container_width=True)
                
                if st.button("✅ Import Books", use_container_width=True):
                    imported_count = 0
                    for _, row in df.iterrows():
                        try:
                            title = row.get('title', '')
                            author = row.get('author', '')
                            year = row.get('year', 2023)
                            genre = row.get('genre', 'Other')
                            language = row.get('language', 'English')
                            publisher = row.get('publisher', '')
                            
                            if title and author:
                                cur.execute("""
                                    INSERT INTO books (title, author, year, genre, language, publisher, available)
                                    VALUES (?, ?, ?, ?, ?, ?, 1)
                                """, (title, author, year, genre, language, publisher))
                                imported_count += 1
                        except Exception as e:
                            st.warning(f"Skipped row due to error: {e}")
                    
                    conn.commit()
                    st.success(f"✅ Successfully imported {imported_count} books!")
                    st.balloons()
                    
            except Exception as e:
                st.error(f"Error reading file: {e}")
    
    with tab3:
        st.markdown("### 🗂️ Database Statistics")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            cur.execute("SELECT COUNT(*) FROM books")
            st.metric("📚 Total Books", cur.fetchone()[0])
            
            cur.execute("SELECT COUNT(*) FROM members")
            st.metric("👥 Total Members", cur.fetchone()[0])
        
        with col2:
            cur.execute("SELECT COUNT(*) FROM borrow WHERE actual_return_date IS NULL")
            st.metric("📖 Active Borrows", cur.fetchone()[0])
            
            cur.execute("SELECT COUNT(*) FROM borrow WHERE actual_return_date IS NOT NULL")
            st.metric("✅ Completed Returns", cur.fetchone()[0])
        
        with col3:
            cur.execute("SELECT SUM(fine) FROM borrow WHERE fine > 0")
            total_fines = cur.fetchone()[0] or 0
            st.metric("💰 Total Fines Collected", f"${total_fines:.2f}")
            
            cur.execute("SELECT AVG(total_borrowed) FROM books WHERE total_borrowed > 0")
            avg_borrowed = cur.fetchone()[0] or 0
            st.metric("📊 Avg. Borrows per Book", f"{avg_borrowed:.1f}")
        
        st.markdown("---")
        st.markdown("### 📈 Collection Growth")
        
        cur.execute("SELECT year, COUNT(*) FROM books GROUP BY year ORDER BY year")
        year_growth = cur.fetchall()
        
        if year_growth:
            df_growth = pd.DataFrame(year_growth, columns=['Year', 'Books Added'])
            
            fig, ax = plt.subplots(figsize=(10, 5))
            ax.plot(df_growth['Year'], df_growth['Books Added'], 
                   marker='o', linewidth=3, markersize=8,
                   color='#ea580c', markerfacecolor='#dc2626')
            ax.fill_between(df_growth['Year'], df_growth['Books Added'], alpha=0.3, color='#fb923c')
            
            ax.set_xlabel('Year', fontsize=12, weight='bold')
            ax.set_ylabel('Number of Books', fontsize=12, weight='bold')
            ax.set_title('Library Collection Growth Over Time', fontsize=14, weight='bold', pad=20)
            ax.grid(True, alpha=0.3, linestyle='--')
            
            plt.tight_layout()
            st.pyplot(fig)

# ---------------------- FOOTER ----------------------
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #718096; padding: 20px;'>"
    "📚 Library Management System Pro © 2024 | Built with Streamlit | Advanced Analytics & Reporting"
    "</div>",
    unsafe_allow_html=True
)