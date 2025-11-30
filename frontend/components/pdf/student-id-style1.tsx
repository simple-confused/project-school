import React from 'react';

interface Props {
  student: {
    first_name: string;
    last_name: string;
    admission_no?: string;
    classroom_name?: string;
    profile_picture_url?: string | null;
    mobile?: string | null;
    address?: string | null;
  };
  school: {
    name: string;
    logo_url?: string | null;
    email?: string | null;
    mobile?: string | null;
    address?: string | null;
  };
}

export const StudentIDStyle1: React.FC<Props> = ({ student, school }) => {
  return (
    <div style={{ width: '1012px', height: '638px', overflow: 'hidden', backgroundColor: '#fff', fontFamily: 'Arial, sans-serif', position: 'relative', border: '1px solid #ddd' }}>
      {/* Header with school info and logo */}
      <div style={{ backgroundColor: '#fff', padding: '16px 24px', display: 'flex', alignItems: 'center', gap: '16px' }}>
        {school.logo_url && (
          <img 
            src={school.logo_url} 
            alt="School Logo" 
            crossOrigin="anonymous"
            style={{ width: '60px', height: '60px', objectFit: 'contain' }}
          />
        )}
        <div style={{ flex: 1 }}>
          <div style={{ fontSize: '20px', fontWeight: 'bold', color: '#000', lineHeight: '1.3' }}>{school.name}</div>
        </div>
        {/* Student Card Title on the right */}
        <div style={{ textAlign: 'right' }}>
          <div style={{ fontSize: '48px', fontWeight: 'bold', color: '#8B1538', letterSpacing: '4px' }}>STUDENT CARD</div>
        </div>
      </div>

      {/* Main Content Area - Side by side layout */}
      <div style={{ display: 'flex', backgroundColor: '#fff', padding: '0', height: 'calc(100% - 92px)' }}>
        {/* Left side - Photo with border */}
        <div style={{ padding: '24px', backgroundColor: '#fff', display: 'flex', flexDirection: 'column', justifyContent: 'flex-start' }}>
          <div style={{ border: '6px solid #8B1538', padding: '6px', backgroundColor: '#fff' }}>
            {student.profile_picture_url ? (
              <img 
                src={student.profile_picture_url} 
                alt="Student" 
                crossOrigin="anonymous"
                style={{ width: '240px', height: '300px', objectFit: 'cover', display: 'block' }}
              />
            ) : (
              <div style={{ width: '240px', height: '300px', backgroundColor: '#8B1538', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <span style={{ color: '#ffffff', fontSize: '80px', fontWeight: 'bold' }}>
                  {(student.first_name?.charAt(0) || '') + (student.last_name?.charAt(0) || '')}
                </span>
              </div>
            )}
          </div>
          {/* Barcode placeholder */}
          <div style={{ marginTop: '16px', height: '60px', background: 'repeating-linear-gradient(90deg, #000 0px, #000 3px, #fff 3px, #fff 6px)', width: '252px' }}></div>
        </div>

        {/* Right side - Student Name and Details */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', backgroundColor: '#fff' }}>
          {/* Student Name Bar */}
          <div style={{ backgroundColor: '#8B1538', padding: '20px 32px', marginTop: '24px', marginRight: '24px', marginLeft: '0' }}>
            <div style={{ fontSize: '36px', fontWeight: 'bold', color: '#fff' }}>
              {student.first_name} {student.last_name}
            </div>
          </div>

          {/* Student Details */}
          <div style={{ flex: 1, padding: '32px', paddingTop: '48px', color: '#000', backgroundColor: '#fff' }}>
            <div style={{ marginBottom: '20px', display: 'flex', alignItems: 'baseline' }}>
              <span style={{ fontSize: '20px', color: '#000', fontWeight: '600', minWidth: '180px' }}>Student ID</span>
              <span style={{ fontSize: '20px', color: '#000' }}>: {student.admission_no || '123-456-7890'}</span>
            </div>

            <div style={{ marginBottom: '20px', display: 'flex', alignItems: 'baseline' }}>
              <span style={{ fontSize: '20px', color: '#000', fontWeight: '600', minWidth: '180px' }}>Class</span>
              <span style={{ fontSize: '20px', color: '#000' }}>: {student.classroom_name || 'Science A'}</span>
            </div>

            <div style={{ marginBottom: '20px', display: 'flex', alignItems: 'baseline' }}>
              <span style={{ fontSize: '20px', color: '#000', fontWeight: '600', minWidth: '180px' }}>Gender</span>
              <span style={{ fontSize: '20px', color: '#000' }}>: Female</span>
            </div>

            <div style={{ marginBottom: '20px', display: 'flex', alignItems: 'baseline' }}>
              <span style={{ fontSize: '20px', color: '#000', fontWeight: '600', minWidth: '180px' }}>Date of Birth</span>
              <span style={{ fontSize: '20px', color: '#000' }}>: January 18, 2005</span>
            </div>

            <div style={{ marginBottom: '20px', display: 'flex', alignItems: 'baseline' }}>
              <span style={{ fontSize: '20px', color: '#000', fontWeight: '600', minWidth: '180px' }}>Valid Until</span>
              <span style={{ fontSize: '20px', color: '#000' }}>: June 2026</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default StudentIDStyle1;
