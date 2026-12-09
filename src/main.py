import uvicorn
import asyncio


async def main():
    uvicorn.run('src.app:get_app', host='0.0.0.0', port=8001, reload=True, factory=True)

if __name__ == '__main__':
    asyncio.run(main())