#!/usr/bin/env python3
"""
Utility script to clean existing CSV/Excel files of duplicates.
Run this script to remove duplicates from your existing data files.
"""

import csv
import openpyxl
import os
import re
from urllib.parse import urlparse, urlunparse
from collections import defaultdict


def normalize_link(link):
    """Remove query strings and fragments for clean deduplication."""
    if not link:
        return ""
    try:
        parsed = urlparse(link)
        normalized = urlunparse(parsed._replace(query="", fragment=""))
        return normalized.lower().strip()
    except Exception:
        return link.lower().strip() if link else ""


def normalize_text(text):
    """Normalize text for duplicate detection."""
    if not text:
        return ""
    # Remove extra whitespace, convert to lowercase, remove common punctuation
    normalized = re.sub(r'\s+', ' ', str(text).strip().lower())
    # Remove common punctuation that might vary
    normalized = re.sub(r'[^\w\s]', '', normalized)
    return normalized


def clean_csv_duplicates(filename):
    """Remove duplicates from CSV file."""
    if not os.path.exists(filename):
        print(f"❌ CSV file not found: {filename}")
        return
    
    print(f"🔍 Cleaning duplicates from CSV: {filename}")
    
    seen_links = set()
    seen_titles = set()
    unique_rows = []
    duplicate_count = 0
    
    # Read existing data
    with open(filename, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames
        
        for row in reader:
            link = normalize_link(row.get('Link', ''))
            title = normalize_text(row.get('Title', ''))
            
            is_duplicate = False
            if link and link in seen_links:
                is_duplicate = True
            elif title and title in seen_titles:
                is_duplicate = True
            elif not link and not title:
                is_duplicate = True
            
            if is_duplicate:
                duplicate_count += 1
                print(f"🚫 Removing duplicate: {row.get('Title', 'No title')}")
            else:
                unique_rows.append(row)
                if link:
                    seen_links.add(link)
                if title:
                    seen_titles.add(title)
    
    # Write cleaned data back
    backup_filename = f"{filename}.backup"
    os.rename(filename, backup_filename)
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(unique_rows)
    
    print(f"✅ CSV cleaned! Original: {len(unique_rows) + duplicate_count} rows")
    print(f"📊 After cleaning: {len(unique_rows)} unique rows")
    print(f"🚫 Removed: {duplicate_count} duplicates")
    print(f"💾 Backup saved as: {backup_filename}")


def clean_excel_duplicates(filename):
    """Remove duplicates from Excel file."""
    if not os.path.exists(filename):
        print(f"❌ Excel file not found: {filename}")
        return
    
    print(f"🔍 Cleaning duplicates from Excel: {filename}")
    
    # Load workbook
    wb = openpyxl.load_workbook(filename)
    ws = wb.active
    
    seen_links = set()
    seen_titles = set()
    rows_to_delete = []
    duplicate_count = 0
    
    # Check each row (skip header)
    for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if not row or len(row) < 6:
            continue
            
        title = normalize_text(str(row[0]) if row[0] else "")
        link = normalize_link(str(row[5]) if row[5] else "")
        
        is_duplicate = False
        if link and link in seen_links:
            is_duplicate = True
        elif title and title in seen_titles:
            is_duplicate = True
        elif not link and not title:
            is_duplicate = True
        
        if is_duplicate:
            rows_to_delete.append(row_num)
            duplicate_count += 1
            print(f"🚫 Marking duplicate for removal: {row[0] if row[0] else 'No title'}")
        else:
            if link:
                seen_links.add(link)
            if title:
                seen_titles.add(title)
    
    # Delete duplicate rows (in reverse order to maintain row numbers)
    for row_num in reversed(rows_to_delete):
        ws.delete_rows(row_num)
    
    # Create backup
    backup_filename = f"{filename}.backup"
    wb_original = openpyxl.load_workbook(filename)
    wb_original.save(backup_filename)
    
    # Save cleaned version
    wb.save(filename)
    
    print(f"✅ Excel cleaned!")
    print(f"📊 Remaining rows: {ws.max_row - 1}")  # -1 for header
    print(f"🚫 Removed: {duplicate_count} duplicates")
    print(f"💾 Backup saved as: {backup_filename}")


def analyze_duplicates(filename, file_type='csv'):
    """Analyze and report duplicates without removing them."""
    if not os.path.exists(filename):
        print(f"❌ File not found: {filename}")
        return
    
    print(f"🔍 Analyzing duplicates in {file_type.upper()}: {filename}")
    
    link_groups = defaultdict(list)
    title_groups = defaultdict(list)
    total_rows = 0
    
    if file_type.lower() == 'csv':
        with open(filename, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader, start=2):  # Start from 2 (after header)
                total_rows += 1
                link = normalize_link(row.get('Link', ''))
                title = normalize_text(row.get('Title', ''))
                
                if link:
                    link_groups[link].append((i, row.get('Title', 'No title')))
                if title:
                    title_groups[title].append((i, row.get('Title', 'No title')))
    
    elif file_type.lower() == 'excel':
        wb = openpyxl.load_workbook(filename)
        ws = wb.active
        
        for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            if not row:
                continue
            total_rows += 1
            
            title = normalize_text(str(row[0]) if row[0] else "")
            link = normalize_link(str(row[5]) if len(row) > 5 and row[5] else "")
            
            if link:
                link_groups[link].append((row_num, str(row[0]) if row[0] else "No title"))
            if title:
                title_groups[title].append((row_num, str(row[0]) if row[0] else "No title"))
    
    # Report duplicate links
    duplicate_links = {k: v for k, v in link_groups.items() if len(v) > 1}
    duplicate_titles = {k: v for k, v in title_groups.items() if len(v) > 1}
    
    print(f"📊 Total rows: {total_rows}")
    print(f"🔗 Duplicate links found: {len(duplicate_links)}")
    print(f"📝 Duplicate titles found: {len(duplicate_titles)}")
    
    if duplicate_links:
        print("\n🔗 Duplicate Links:")
        for link, occurrences in list(duplicate_links.items())[:5]:  # Show first 5
            print(f"  Link: {link}")
            for row_num, title in occurrences:
                print(f"    Row {row_num}: {title}")
    
    if duplicate_titles:
        print("\n📝 Duplicate Titles:")
        for title, occurrences in list(duplicate_titles.items())[:5]:  # Show first 5
            print(f"  Title: {title}")
            for row_num, _ in occurrences:
                print(f"    Row {row_num}")


def main():
    """Main function to run duplicate cleaning."""
    csv_file = "bleeping_articles.csv"
    excel_file = "bleeping_articles.xlsx"
    
    print("🧹 BleepingComputer Duplicate Cleaner")
    print("=" * 50)
    
    # Analyze first
    print("\n📊 ANALYSIS PHASE")
    if os.path.exists(csv_file):
        analyze_duplicates(csv_file, 'csv')
    
    if os.path.exists(excel_file):
        print()
        analyze_duplicates(excel_file, 'excel')
    
    # Ask for confirmation
    print("\n" + "=" * 50)
    response = input("Do you want to proceed with cleaning? (y/N): ").strip().lower()
    
    if response in ['y', 'yes']:
        print("\n🧹 CLEANING PHASE")
        
        # Clean CSV
        if os.path.exists(csv_file):
            clean_csv_duplicates(csv_file)
        
        # Clean Excel
        if os.path.exists(excel_file):
            print()
            clean_excel_duplicates(excel_file)
        
        print("\n✅ Cleaning completed!")
    else:
        print("❌ Cleaning cancelled.")


if __name__ == "__main__":
    main()