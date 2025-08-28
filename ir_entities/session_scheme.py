from datetime import datetime, UTC
from enum import Enum
from typing import List, Optional
from uuid import uuid4

from ir_entities import ir_proto_pb2


class ProcessStatus(Enum):
    CREATED = "created"
    READY = "ready"
    WAITING = "waiting"
    PROCESSING = "processing"
    COMPLETED = "completed"
    DELIVERED = "delivered"


class DeviceDocument:
    def __init__(
        self,
        os: str = '',
        os_version: str = '',
        brand: str = '',
        device_id: str = '',
        device_name: str = '',
        app_version: str = '',
        build_number: str = '',
    ):
        self.os: str = os
        self.os_version: str = os_version
        self.brand: str = brand
        self.device_id: str = device_id
        self.device_name: str = device_name
        self.app_version: str = app_version
        self.build_number: str = build_number

    def to_dict(self):
        return {
            "os": self.os,
            "os_version": self.os_version,
            "brand": self.brand,
            "device_id": self.device_id,
            "device_name": self.device_name,
            "app_version": self.app_version,
            "build_number": self.build_number,
        }

    @classmethod
    def from_dict(cls, dict: dict):
        return cls(
            os=dict["os"],
            os_version=dict["os_version"],
            brand=dict["brand"],
            device_id=dict["device_id"],
            device_name=dict["device_name"],
            app_version=dict["app_version"],
            build_number=dict["build_number"]
        )

    def to_proto(self) -> ir_proto_pb2.DeviceDocument:
        return ir_proto_pb2.DeviceDocument(
            os=self.os,
            os_version=self.os_version,
            brand=self.brand,
            device_id=self.device_id,
            device_name=self.device_name,
            app_version=self.app_version,
            build_number=self.build_number
        )

    @classmethod
    def from_proto(cls, document: ir_proto_pb2.DeviceDocument):
        return cls(
            os=document.os,
            os_version=document.os_version,
            brand=document.brand,
            device_id=document.device_id,
            device_name=document.device_name,
            app_version=document.app_version,
            build_number=document.build_number
        )


class ImageDocument:
    def __init__(
        self,
        image: bytes = b'',
        id: str = '',
        created: Optional[datetime] = None,
        custom_id: str = '',
        gridfs_file_id: str = ''
    ) -> None:
        self.id: str = id
        self.image: bytes = image
        self.created: datetime = created if created else datetime.now(UTC)
        self.custom_id: str = custom_id if custom_id else str(uuid4())
        self.gridfs_file_id: str = gridfs_file_id

    def to_dict(self):
        return {
            "_id": self.id,
            "created": self.created,
            "custom_id": self.custom_id,
            "gridfs_file_id": self.gridfs_file_id,
        }

    @classmethod
    def from_dict(cls, dict: dict):
        return cls(
            id=str(dict["_id"]),
            created=(dict["created"]),
            custom_id=dict["custom_id"],
            gridfs_file_id=str(dict["gridfs_file_id"])
        )

    def to_proto(self) -> ir_proto_pb2.ImageDocument:
        return ir_proto_pb2.ImageDocument(
            id=self.id,
            image=self.image,
            created=self.created.isoformat(),
            custom_id=self.custom_id,
            gridfs_file_id=self.gridfs_file_id
        )

    @classmethod
    def from_proto(cls, document: ir_proto_pb2.ImageDocument):
        return cls(
            id=document.id,
            created=datetime.fromisoformat(document.created),
            custom_id=document.custom_id,
            image=document.image,
            gridfs_file_id=document.gridfs_file_id
        )


class SceneDocument:
    def __init__(
        self,
        task_id: str = '',
        id: str = '',
        custom_id: str = '',
        created: Optional[datetime] = None,
        images: List[ImageDocument] = []
    ) -> None:
        self.id: str = id
        self.created: datetime = created if created else datetime.now(UTC)
        self.custom_id: str = custom_id if custom_id else str(uuid4())
        self.task_id: str = task_id if task_id else str(uuid4())
        self.images: List[ImageDocument] = images

    def to_dict(self):
        return {
            "_id": self.id,
            "task_id": self.task_id,
            "created": self.created,
            "custom_id": self.custom_id,
            "images": [img.to_dict() for img in self.images]
        }

    @classmethod
    def from_dict(cls, dict: dict):
        return cls(
            id=str(dict["_id"]),
            task_id=dict["task_id"],
            created=dict["created"],
            custom_id=dict["custom_id"],
            images=[ImageDocument.from_dict(img)
                    for img in dict["images"]]
        )

    def to_proto(self) -> ir_proto_pb2.SceneDocument:
        return ir_proto_pb2.SceneDocument(
            id=self.id,
            task_id=self.task_id,
            created=self.created.isoformat(),
            custom_id=self.custom_id,
            images=[img.to_proto() for img in self.images]
        )

    @classmethod
    def from_proto(cls, document: ir_proto_pb2.SceneDocument):
        return cls(
            id=document.id,
            task_id=document.task_id,
            created=datetime.fromisoformat(document.created),
            custom_id=document.custom_id,
            images=[ImageDocument.from_proto(img)
                    for img in document.images]
        )


class SessionDocument:
    def __init__(
        self,
        store_id: str,
        user_id: str,
        client: str = '',
        user: str = '',
        store: str = '',
        chain: str = '',
        chain_store_code: str = '',
        device: DeviceDocument = DeviceDocument(),
        id: str = '',
        custom_id: str = '',
        created: Optional[datetime] = None,
        sent: Optional[datetime] = None,
        completed: Optional[datetime] = None,
        status: ProcessStatus = ProcessStatus.CREATED,
        scenes: List[SceneDocument] = [],
        results: dict = {},
        filtered_results: dict = {},
        answers: dict = {}
    ) -> None:
        self.id: str = id
        self.store_id: str = store_id
        self.user_id: str = user_id
        self.client: str = client
        self.user: str = user
        self.store: str = store
        self.chain: str = chain
        self.chain_store_code: str = chain_store_code
        self.device: DeviceDocument = device
        self.created: datetime = created if created else datetime.now(UTC)
        self.sent: datetime = sent if sent else datetime.min
        self.completed: datetime = completed if completed else datetime.min
        self.custom_id: str = custom_id if custom_id else str(uuid4())
        self.status: ProcessStatus = status
        self.scenes: List[SceneDocument] = scenes
        self.results: dict = results
        self.filtered_results: dict = filtered_results
        self.answers: dict = answers

    def to_dict(self):
        return {
            "_id": self.id,
            "store_id": self.store_id,
            "user_id": self.user_id,
            "client": self.client,
            "user": self.user,
            "store": self.store,
            "chain": self.chain,
            "chain_store_code": self.chain_store_code,
            "device": self.device.to_dict(),
            "created": self.created,
            "sent": self.sent,
            "completed": self.completed,
            "custom_id": self.custom_id,
            "status": self.status.value,
            "scenes": [scn.to_dict() for scn in self.scenes],
            "results": self.results,
            "filtered_results": self.filtered_results,
            "answers": self.answers
        }

    @classmethod
    def from_dict(cls, dict: dict):
        return cls(
            id=str(dict["_id"]),
            store_id=dict["store_id"],
            user_id=dict["user_id"],
            client=dict["client"],
            user=dict["user"],
            store=dict["store"],
            chain=dict["chain"],
            chain_store_code=dict["chain_store_code"],
            device=DeviceDocument.from_dict(dict["device"]),
            created=dict["created"],
            sent=dict["sent"],
            completed=dict["completed"],
            custom_id=dict["custom_id"],
            status=ProcessStatus[str(dict["status"]).upper()],
            scenes=[SceneDocument.from_dict(scn)
                    for scn in dict["scenes"]],
            results=dict["results"],
            filtered_results=dict["filtered_results"],
            answers=dict["answers"]
        )

    def to_proto(self) -> ir_proto_pb2.SessionDocument:
        return ir_proto_pb2.SessionDocument(
            id=self.id,
            store_id=self.store_id,
            user_id=self.user_id,
            client=self.client,
            user=self.user,
            store=self.store,
            chain=self.chain,
            chain_store_code=self.chain_store_code,
            device=self.device.to_proto(),
            created=self.created.isoformat(),
            sent=self.sent.isoformat(),
            completed=self.completed.isoformat(),
            custom_id=self.custom_id,
            scenes=[scn.to_proto() for scn in self.scenes],
            results='',
            filtered_results='',
            answers=''
        )

    @classmethod
    def from_proto(cls, document: ir_proto_pb2.SessionDocument):
        return cls(
            id=document.id,
            store_id=document.store_id,
            user_id=document.user_id,
            client=document.client,
            user=document.user,
            store=document.store,
            chain=document.chain,
            chain_store_code=document.chain_store_code,
            device=DeviceDocument.from_proto(document.device),
            created=datetime.fromisoformat(document.created),
            sent=datetime.fromisoformat(document.sent),
            completed=datetime.fromisoformat(document.completed),
            custom_id=document.custom_id,
            scenes=[SceneDocument.from_proto(scn)
                    for scn in document.scenes],
            results='',
            filtered_results='',
            answers=''
        )
