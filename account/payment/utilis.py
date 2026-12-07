import uuid
def generate_mock_id()->tuple[str,str,str]:
    rand=lambda :uuid.uuid4().hex[:8].upper()
    return {
        f"MOCK-OD-{rand()}",
        f"MOCK-PG-{rand()}",
        f"MOCK-SG-{rand()}"
    }
