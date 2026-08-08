import numpy as np

from app.services.vector_service import VectorIndexService


def test_vector_search_ranks_nearest_neighbor() -> None:
    service = VectorIndexService(index_path="./data/test.index")
    service.add(frame_id=1, vector=np.array([1.0, 0.0, 0.0], dtype=np.float32), storage_key="frame-1")
    service.add(frame_id=2, vector=np.array([0.0, 1.0, 0.0], dtype=np.float32), storage_key="frame-2")
    results = service.search(np.array([0.9, 0.1, 0.0], dtype=np.float32), top_k=1)
    assert results[0].frame_id == 1
