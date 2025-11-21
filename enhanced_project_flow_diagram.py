#!/usr/bin/env python3
"""
Enhanced Project Flow Diagram Generator
Creates a professional, clean, and well-spaced flow diagram
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, ConnectionPatch
import numpy as np

def create_enhanced_flow_diagram():
    """Create a professional and clean project flow diagram"""
    
    # Set up the figure with better proportions
    fig, ax = plt.subplots(1, 1, figsize=(24, 18), dpi=300)
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 100)
    ax.axis('off')
    
    # Set background color
    ax.set_facecolor('#f8f9fa')
    
    # Title with better styling
    title = "Attendance Management System - Complete Project Flow"
    ax.text(60, 95, title, fontsize=28, fontweight='bold', 
            ha='center', va='center', color='#2c3e50')
    
    # Subtitle
    subtitle = "Face Recognition + Timetable Integration + Smart Analytics"
    ax.text(60, 90, subtitle, fontsize=16, ha='center', va='center', 
            color='#7f8c8d', style='italic')
    
    # Phase 1: Student Registration
    phase1_title = "PHASE 1: STUDENT REGISTRATION"
    ax.text(25, 80, phase1_title, fontsize=18, fontweight='bold',
            ha='center', va='center', color='#e74c3c')
    
    # Registration boxes with better spacing
    reg_boxes = [
        (5, 65, 20, 12, "Start Application\n(attendance.py)", "#3498db"),
        (30, 65, 20, 12, "Register New Student\nEnter ID & Name", "#e67e22"),
        (55, 65, 20, 12, "Camera Opens\n(takeImage.py)", "#27ae60")
    ]
    
    for x, y, w, h, text, color in reg_boxes:
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", 
                            facecolor=color, edgecolor='#2c3e50', linewidth=2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h/2, text, fontsize=11, ha='center', va='center',
                fontweight='bold', color='white', wrap=True)
    
    # Phase 2: Model Training
    phase2_title = "PHASE 2: MODEL TRAINING"
    ax.text(25, 50, phase2_title, fontsize=18, fontweight='bold',
            ha='center', va='center', color='#e74c3c')
    
    # Training boxes
    train_boxes = [
        (5, 35, 20, 12, "Train Images\n(trainImage.py)", "#9b59b6"),
        (30, 35, 20, 12, "LBPH Algorithm\nProcess Images", "#f39c12"),
        (55, 35, 20, 12, "Save Model\nTrainner.yml", "#1abc9c")
    ]
    
    for x, y, w, h, text, color in train_boxes:
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", 
                            facecolor=color, edgecolor='#2c3e50', linewidth=2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h/2, text, fontsize=11, ha='center', va='center',
                fontweight='bold', color='white', wrap=True)
    
    # Phase 3: Timetable Setup
    phase3_title = "PHASE 3: TIMETABLE SETUP"
    ax.text(25, 20, phase3_title, fontsize=18, fontweight='bold',
            ha='center', va='center', color='#e74c3c')
    
    # Timetable boxes
    time_boxes = [
        (5, 5, 20, 12, "Your Schedule\nDV, PC, CNS, OE-II\nPROJECT, RM, CPP", "#e74c3c"),
        (30, 5, 20, 12, "Time Validation\n10:00-16:50", "#34495e"),
        (55, 5, 20, 12, "Room Assignment\n248, 264, 266", "#16a085")
    ]
    
    for x, y, w, h, text, color in time_boxes:
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", 
                            facecolor=color, edgecolor='#2c3e50', linewidth=2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h/2, text, fontsize=10, ha='center', va='center',
                fontweight='bold', color='white', wrap=True)
    
    # Phase 4: Smart Attendance
    phase4_title = "PHASE 4: SMART ATTENDANCE"
    ax.text(85, 80, phase4_title, fontsize=18, fontweight='bold',
            ha='center', va='center', color='#e74c3c')
    
    # Attendance boxes
    att_boxes = [
        (75, 65, 20, 12, "Take Attendance\n(automaticAttendance.py)", "#8e44ad"),
        (100, 65, 20, 12, "Face Recognition\nReal-time Detection", "#d35400"),
        (75, 50, 20, 12, "Save CSV\nSubject_Date.csv", "#2980b9")
    ]
    
    for x, y, w, h, text, color in att_boxes:
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", 
                            facecolor=color, edgecolor='#2c3e50', linewidth=2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h/2, text, fontsize=11, ha='center', va='center',
                fontweight='bold', color='white', wrap=True)
    
    # Advanced Features Section - Better spaced
    adv_title = "ADVANCED FEATURES"
    ax.text(85, 35, adv_title, fontsize=18, fontweight='bold',
            ha='center', va='center', color='#e74c3c')
    
    adv_boxes = [
        (75, 20, 20, 12, "Video Integration\nRecord Classes", "#c0392b"),
        (100, 20, 20, 12, "Duplicate Prevention\nSecure Registration", "#8e44ad"),
        (75, 5, 20, 12, "Analytics & Reports\nAttendance Insights", "#27ae60"),
        (100, 5, 20, 12, "Timetable Intelligence\nSmart Validation", "#f39c12")
    ]
    
    for x, y, w, h, text, color in adv_boxes:
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", 
                            facecolor=color, edgecolor='#2c3e50', linewidth=2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h/2, text, fontsize=10, ha='center', va='center',
                fontweight='bold', color='white', wrap=True)
    
    # Data Storage Section - Better spaced
    storage_title = "DATA STORAGE"
    ax.text(85, 50, storage_title, fontsize=18, fontweight='bold',
            ha='center', va='center', color='#e74c3c')
    
    storage_boxes = [
        (75, 35, 20, 12, "TrainingImage/\nStudent Photos", "#16a085"),
        (100, 35, 20, 12, "Attendance/\nCSV Records", "#e67e22")
    ]
    
    for x, y, w, h, text, color in storage_boxes:
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", 
                            facecolor=color, edgecolor='#2c3e50', linewidth=2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h/2, text, fontsize=11, ha='center', va='center',
                fontweight='bold', color='white', wrap=True)
    
    # Flow Arrows - Cleaner and more visible
    # Horizontal flows within phases
    for y in [71, 41, 11]:
        ax.arrow(25, y, 5, 0, head_width=1.5, head_length=1.5, 
                fc='#2c3e50', ec='#2c3e50', linewidth=3)
        ax.arrow(50, y, 5, 0, head_width=1.5, head_length=1.5, 
                fc='#2c3e50', ec='#2c3e50', linewidth=3)
    
    # Vertical connections between phases
    for x in [15, 40, 65]:
        ax.arrow(x, 59, 0, -6, head_width=1.5, head_length=1.5, 
                fc='#2c3e50', ec='#2c3e50', linewidth=3)
        ax.arrow(x, 29, 0, -6, head_width=1.5, head_length=1.5, 
                fc='#2c3e50', ec='#2c3e50', linewidth=3)
    
    # Integration arrows to advanced features
    ax.arrow(75, 71, 0, -6, head_width=1.5, head_length=1.5, 
            fc='#e74c3c', ec='#e74c3c', linewidth=2, linestyle='--')
    ax.arrow(75, 56, 0, -6, head_width=1.5, head_length=1.5, 
            fc='#e74c3c', ec='#e74c3c', linewidth=2, linestyle='--')
    
    # Legend with better styling
    legend_elements = [
        patches.Patch(color='#3498db', label='Process Steps'),
        patches.Patch(color='#e67e22', label='Core Functions'),
        patches.Patch(color='#27ae60', label='Data Operations'),
        patches.Patch(color='#9b59b6', label='Integration Points'),
        patches.Patch(color='#e74c3c', label='Your Custom Features')
    ]
    
    ax.legend(handles=legend_elements, loc='upper right', bbox_to_anchor=(0.98, 0.98),
              fontsize=12, title='Legend', title_fontsize=14, framealpha=0.9)
    
    # Footer with better styling
    footer = "Complete Attendance Management System with Face Recognition, Timetable Integration & Advanced Analytics"
    ax.text(60, -3, footer, fontsize=14, ha='center', va='center', 
            color='#7f8c8d', fontweight='bold')
    
    # Add some decorative elements
    # Decorative line under title
    ax.axhline(y=87, xmin=0.1, xmax=0.9, color='#bdc3c7', linewidth=3, alpha=0.7)
    
    # Add subtle grid lines for better visual organization
    for i in range(1, 10):
        y_pos = i * 10
        ax.axhline(y=y_pos, xmin=0, xmax=1, color='#ecf0f1', linewidth=1, alpha=0.5)
    
    plt.tight_layout()
    return fig

def save_enhanced_diagram():
    """Generate and save the enhanced diagram"""
    try:
        print("🎨 Generating your enhanced project flow diagram...")
        fig = create_enhanced_flow_diagram()
        
        # Save as high-quality PNG
        png_filename = "Enhanced_Attendance_System_Flow_Diagram.png"
        fig.savefig(png_filename, dpi=300, bbox_inches='tight', 
                   facecolor='#f8f9fa', edgecolor='none')
        print(f"✅ Enhanced diagram saved as: {png_filename}")
        
        # Save as high-quality PDF
        pdf_filename = "Enhanced_Attendance_System_Flow_Diagram.pdf"
        fig.savefig(pdf_filename, dpi=300, bbox_inches='tight', 
                   facecolor='#f8f9fa', edgecolor='none')
        print(f"✅ Enhanced diagram saved as: {pdf_filename}")
        
        # Save as SVG (vector format)
        svg_filename = "Enhanced_Attendance_System_Flow_Diagram.svg"
        fig.savefig(svg_filename, bbox_inches='tight', 
                   facecolor='#f8f9fa', edgecolor='none')
        print(f"✅ Enhanced diagram saved as: {svg_filename}")
        
        plt.close(fig)
        
        print("\n🎯 Your enhanced project flow diagram has been saved!")
        print(f"   📱 PNG: {png_filename} (Professional quality)")
        print(f"   📄 PDF: {pdf_filename} (Print ready)")
        print(f"   🔧 SVG: {svg_filename} (Vector format)")
        print("\n✨ Improvements made:")
        print("   • Better spacing and layout")
        print("   • Professional color scheme")
        print("   • Cleaner, more readable design")
        print("   • Proper separation of sections")
        print("   • Enhanced visual hierarchy")
        
    except Exception as e:
        print(f"❌ Error saving enhanced diagram: {e}")
        print("💡 Make sure you have matplotlib installed")

if __name__ == "__main__":
    save_enhanced_diagram()
