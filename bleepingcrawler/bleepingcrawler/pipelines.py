# pipelines.py - IMPROVED VERSION
import openpyxl
import csv
import os
import logging
from urllib.parse import urlparse, urlunparse
from openpyxl.utils import get_column_letter


class CSVPipeline:
    def open_spider(self, spider):
        self.filename = "bleeping_articles.csv"
        self.seen_links = set()
        self.seen_titles = set()
        self.duplicate_count = 0
        
        try:
            # Check if file exists and load existing links
            if os.path.exists(self.filename):
                with open(self.filename, 'r', newline='', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row.get('Link'):
                            normalized_link = self.normalize_link(row['Link'])
                            if normalized_link:
                                self.seen_links.add(normalized_link)
                        if row.get('Title'):
                            normalized_title = self.normalize_text(row['Title'])
                            if normalized_title:
                                self.seen_titles.add(normalized_title)
                                                     
                # Open file in append mode
                self.file = open(self.filename, 'a', newline='', encoding='utf-8')
                self.writer = csv.writer(self.file)
                spider.logger.info(f"📄 Appending to existing CSV: {self.filename}")
                spider.logger.info(f"📊 Loaded {len(self.seen_links)} existing links and {len(self.seen_titles)} titles")
            else:
                # Create new file with headers
                self.file = open(self.filename, 'w', newline='', encoding='utf-8')
                self.writer = csv.writer(self.file)
                self.writer.writerow(["Title", "Author", "Date", "Category", "Description", "Link"])
                spider.logger.info(f"📄 Created new CSV: {self.filename}")
                
        except Exception as e:
            spider.logger.error(f"Error opening CSV file: {e}")
            raise
    
    def process_item(self, item, spider):
        try:
            link = self.normalize_link(item.get("link", ""))
            title = self.normalize_text(item.get("title", ""))
            # Skip duplicates
            if link in self.seen_links:
                spider.logger.info(f"Skipping duplicate: {link}")
                return item

            # Check for duplicates using both link and title
            is_duplicate = False
            duplicate_reason = ""
            
            if link and link in self.seen_links:
                is_duplicate = True
                duplicate_reason = f"duplicate link: {link}"
            elif title and title in self.seen_titles:
                is_duplicate = True
                duplicate_reason = f"duplicate title: {title}"
            elif not link and not title:
                is_duplicate = True
                duplicate_reason = "missing both link and title"
            
            if is_duplicate:
                self.duplicate_count += 1
                spider.logger.info(f"🚫 Skipping CSV duplicate #{self.duplicate_count}: {duplicate_reason}")
                return item
            
            # Ensure all fields are strings and handle None values
            row_data = [
                str(item.get("title", "")).strip(),
                str(item.get("author", "")).strip(),
                str(item.get("date", "")).strip(),
                str(item.get("category", "")).strip(),
                str(item.get("description", "")).strip(),
                link if link else str(item.get("link", "")).strip(),
            ]
            
            # Write new row
            self.writer.writerow(row_data)
            self.file.flush()  # Ensure data is written immediately
            # Track this item to prevent future duplicates
            if link:
                self.seen_links.add(link)
            if title:
                self.seen_titles.add(title)
            spider.logger.info(f"💾 Saved to CSV: {item.get('title', 'No title')}")
            
        except Exception as e:
            spider.logger.error(f"Error processing item in CSV pipeline: {e}")
            
        return item
    
    def close_spider(self, spider):
        try:
            self.file.close()
            spider.logger.info(f"✅ CSV file closed: {self.filename}")
            spider.logger.info(f"📊 Total unique articles in CSV: {len(self.seen_links)}")
            spider.logger.info(f"🚫 Total duplicates skipped in CSV: {self.duplicate_count}")
        except Exception as e:
            spider.logger.error(f"Error closing CSV file: {e}")
    
    @staticmethod
    def normalize_link(link):
        """Remove query strings and fragments for clean deduplication."""
        if not link:
            return ""
        try:
            parsed = urlparse(link)
            return urlunparse(parsed._replace(query="", fragment=""))
        except Exception:
            return link

    @staticmethod
    def normalize_text(text):
        """Normalize text for duplicate detection."""
        if not text:
            return ""
        # Remove extra whitespace, convert to lowercase, remove common punctuation
        import re
        normalized = re.sub(r'\s+', ' ', str(text).strip())
        # Remove common punctuation that might vary
        normalized = re.sub(r'[^\w\s]', '', normalized)
        return normalized


class ExcelPipeline:
    def open_spider(self, spider):
        self.filename = "bleeping_articles.xlsx"
        self.seen_links = set()
        self.seen_titles = set()  # Additional check for titles
        self.duplicate_count = 0

        try:
            # Load existing file or create new one
            if os.path.exists(self.filename):
                self.wb = openpyxl.load_workbook(self.filename)
                self.ws = self.wb.active
                
                # Load existing links and titles from Excel
                for row in self.ws.iter_rows(min_row=2, values_only=True):
                    if row and len(row) >= 6 :
                        # Track links (column 6)
                        if row[5]:
                            normalized_link = self.normalize_link(str(row[5]))
                            if normalized_link:
                                self.seen_links.add(normalized_link)
                         # Track titles (column 1)
                        if row[0]:
                            normalized_title = self.normalize_text(str(row[0]))
                            if normalized_title:
                                self.seen_titles.add(normalized_title)
                                
                spider.logger.info(f"📊 Loaded existing Excel: {self.filename}")
                spider.logger.info(f"📊 Loaded {len(self.seen_links)} existing links and {len(self.seen_titles)} titles")
            else:
                self.wb = openpyxl.Workbook()
                self.ws = self.wb.active
                self.ws.title = "BleepingComputer Articles"
                
                # Create headers
                headers = ["Title", "Author", "Date", "Category", "Description", "Link"]
                self.ws.append(headers)
                
                # Style headers
                for cell in self.ws[1]:
                    cell.font = openpyxl.styles.Font(bold=True)
                    
                spider.logger.info(f"📊 Created new Excel: {self.filename}")
                
        except Exception as e:
            spider.logger.error(f"Error opening Excel file: {e}")
            raise

    def process_item(self, item, spider):
        try:
            link = self.normalize_link(item.get("link", ""))
            title = self.normalize_text(item.get("title", ""))

            # Skip duplicates
            if link in self.seen_links:
                spider.logger.info(f"Skipping duplicate for Excel: {link}")
                return item
            # Check for duplicates using both link and title
            is_duplicate = False
            duplicate_reason = ""
            
            if link and link in self.seen_links:
                is_duplicate = True
                duplicate_reason = f"duplicate link: {link}"
            elif title and title in self.seen_titles:
                is_duplicate = True
                duplicate_reason = f"duplicate title: {title}"
            elif not link and not title:
                is_duplicate = True
                duplicate_reason = "missing both link and title"

            if is_duplicate:
                self.duplicate_count += 1
                spider.logger.info(f"🚫 Skipping Excel duplicate #{self.duplicate_count}: {duplicate_reason}")
                return item

            # Prepare row data with proper handling of None values
            row_data = [
                str(item.get("title", "")).strip(),
                str(item.get("author", "")).strip(),
                str(item.get("date", "")).strip(),
                str(item.get("category", "")).strip(),
                str(item.get("description", "")).strip(),
                link if link else str(item.get("link", "")).strip(),
            ]

            # Append new row
            self.ws.append(row_data)
            # Track this item to prevent future duplicates
            if link:
                self.seen_links.add(link)
            if title:
                self.seen_titles.add(title)
            spider.logger.info(f"💾 Saved to Excel: {item.get('title', 'No title')}")
            
        except Exception as e:
            spider.logger.error(f"Error processing item in Excel pipeline: {e}")
            
        return item

    def close_spider(self, spider):
        try:
            # Auto-adjust column widths
            for col in self.ws.columns:
                max_length = 0
                col_letter = get_column_letter(col[0].column)
                
                for cell in col:
                    if cell.value:
                        cell_length = len(str(cell.value))
                        max_length = max(max_length, cell_length)
                
                # Set width with reasonable limits
                adjusted_width = min(max_length + 2, 50)  # Max width of 50
                self.ws.column_dimensions[col_letter].width = adjusted_width

            # Save workbook
            self.wb.save(self.filename)
            spider.logger.info(f"✅ Excel file saved: {self.filename}")
            spider.logger.info(f"📊 Total unique articles in Excel: {len(self.seen_links)}")
            
        except Exception as e:
            spider.logger.error(f"Error saving Excel file: {e}")

    @staticmethod
    def normalize_link(link):
        """Remove query strings and fragments for clean deduplication."""
        if not link:
            return ""
        try:
            parsed = urlparse(link)
            return urlunparse(parsed._replace(query="", fragment=""))
        except Exception:
            return link