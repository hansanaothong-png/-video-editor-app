import os
import shutil
import uuid
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List
import hashlib
from ..config import settings

class FileManager:
    """Handles all file operations"""
    
    def __init__(self):
        self.upload_dir = settings.UPLOAD_DIR
        self.output_dir = settings.OUTPUT_DIR
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Create required directories if they don't exist"""
        for directory in [self.upload_dir, self.output_dir]:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def save_upload(self, file_content: bytes, original_filename: str) -> Dict:
        """Save uploaded file with unique name"""
        # Generate unique filename
        ext = os.path.splitext(original_filename)[1]
        unique_id = uuid.uuid4().hex
        filename = f"{unique_id}{ext}"
        file_path = os.path.join(self.upload_dir, filename)
        
        # Save file
        with open(file_path, 'wb') as f:
            f.write(file_content)
        
        return {
            'filename': filename,
            'file_path': file_path,
            'original_name': original_filename,
            'size': len(file_content),
            'ext': ext
        }
    
    def get_file_size(self, file_path: str) -> int:
        """Get file size in bytes"""
        try:
            return os.path.getsize(file_path)
        except:
            return 0
    
    def delete_file(self, file_path: str) -> bool:
        """Delete a file if it exists"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception as e:
            print(f"Error deleting file {file_path}: {e}")
            return False
    
    def move_file(self, source: str, destination: str) -> bool:
        """Move file from source to destination"""
        try:
            shutil.move(source, destination)
            return True
        except Exception as e:
            print(f"Error moving file: {e}")
            return False
    
    def copy_file(self, source: str, destination: str) -> bool:
        """Copy file from source to destination"""
        try:
            shutil.copy2(source, destination)
            return True
        except Exception as e:
            print(f"Error copying file: {e}")
            return False
    
    def get_file_hash(self, file_path: str, algorithm: str = 'md5') -> Optional[str]:
        """Get file hash for deduplication"""
        try:
            hash_func = hashlib.new(algorithm)
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b''):
                    hash_func.update(chunk)
            return hash_func.hexdigest()
        except Exception as e:
            print(f"Error hashing file: {e}")
            return None
    
    def cleanup_old_files(self, days: int = 7) -> List[str]:
        """Delete files older than specified days"""
        deleted = []
        cutoff = datetime.now() - timedelta(days=days)
        
        for directory in [self.upload_dir, self.output_dir]:
            for root, dirs, files in os.walk(directory):
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        mtime = datetime.fromtimestamp(os.path.getmtime(file_path))
                        if mtime < cutoff:
                            os.remove(file_path)
                            deleted.append(file_path)
                    except:
                        pass
        
        return deleted
    
    def get_disk_usage(self) -> Dict:
        """Get disk usage statistics"""
        total_size = 0
        file_count = 0
        
        for directory in [self.upload_dir, self.output_dir]:
            if os.path.exists(directory):
                for root, dirs, files in os.walk(directory):
                    for file in files:
                        file_path = os.path.join(root, file)
                        try:
                            total_size += os.path.getsize(file_path)
                            file_count += 1
                        except:
                            pass
        
        return {
            'total_size_bytes': total_size,
            'total_size_mb': total_size / (1024 * 1024),
            'file_count': file_count
        }
    
    def get_output_path(self, input_path: str, extension: str = '.mp4') -> str:
        """Generate output file path"""
        filename = os.path.basename(input_path)
        name_without_ext = os.path.splitext(filename)[0]
        output_filename = f"{name_without_ext}_processed{extension}"
        return os.path.join(self.output_dir, output_filename)