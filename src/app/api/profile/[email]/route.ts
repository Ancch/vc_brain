import { NextResponse } from 'next/server';

export async function GET(_req: Request, { params }: { params: Promise<{ email: string }> }) {
  try {
    const { email } = await params;
    const decodedEmail = decodeURIComponent(email);
    const res = await fetch(`http://localhost:8000/api/founders/profile/${encodeURIComponent(decodedEmail)}`, {
      cache: 'no-store',
    });
    const data = await res.json();
    return NextResponse.json(data);
  } catch (error) {
    return NextResponse.json({ onboarded: false, role: 'investor' }, { status: 200 });
  }
}
