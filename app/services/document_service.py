from abc import ABC, abstractmethod;
from fastapi import UploadFile, File;

class DocumentService(ABC) :
    """
    Class to accept PDF files, parse them and
     process them to markdown
     and upload them to the cloud storage.
    """

    @abstractmethod
    def upload_file(self, file: UploadFile = File(...)) -> object :
        """
        This method's implementation should accept a file as input,
        and upload it with the same name in the local storage in the
        `uploads` directory. It will first verify if the file is a PDF
        or not.
        """
        ...

    @abstractmethod
    def convert_to_markdown(self, file_name: str) -> object :
        """
        This method's implementation should pick up the file by the name
        `file_name` from `uploads` directory and convert it to markdown file
        using pypdf. Keep the markdown file in `uploads/converted` folder
        """
        ...