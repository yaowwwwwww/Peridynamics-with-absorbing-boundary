program boundary_1d
implicit none

integer, parameter :: nphys=1000, nall=nphys+2, maxfam=10, nt=3000
real(8), parameter :: length=500.0d0, dx=length/nphys, delta=3.015d0*dx
real(8), parameter :: rho=2480.0d0, young=24.4d9, dt=1.0d-4
real(8), parameter :: pi=3.141592653589793d0, fc=50.0d0, t0=0.02d0
real(8), parameter :: source_amplitude=1.0d0
real(8) :: x(nall), u(nall), v(nall), a(nall), force(nall), corr(nall)
real(8) :: time(nt), source_hist(nt), probe_u(nt), probe_v(nt), probe_a(nt)
integer :: family(nall,maxfam), nfamily(nall)
integer :: i,j,k,step,src,probe
real(8) :: xi,eta,stretch,fac,rad,vol,area,bc,cwave,source_acc
real(8) :: trial_energy, analytical_energy, scr
character(len=32) :: mode
logical :: absorb_right

call get_command_argument(1,mode)
absorb_right = trim(adjustl(mode)) /= 'reflecting'

area=dx*dx
vol=dx**3
rad=0.5d0*dx
bc=2.0d0*young/(area*delta**2)
cwave=dsqrt(young/rho)
analytical_energy=0.5d0*young*1.0d-6

do i=1,nphys
    x(i)=0.5d0*dx+(i-1)*dx
enddo
x(nphys+1)=-0.5d0*dx
x(nphys+2)=length+0.5d0*dx

nfamily=0
family=0
do i=1,nall
    do j=1,nall
        if(i==j) cycle
        xi=dabs(x(j)-x(i))
        if(xi<=delta)then
            nfamily(i)=nfamily(i)+1
            family(i,nfamily(i))=j
        endif
    enddo
enddo

! Surface correction from a uniform 0.001 strain, matching the slope executable.
do i=1,nall
    trial_energy=0.0d0
    do k=1,nfamily(i)
        j=family(i,k)
        xi=dabs(x(j)-x(i))
        if(xi<=delta-rad)then
            fac=1.0d0
        elseif(xi<=delta+rad)then
            fac=(delta+rad-xi)/(2.0d0*rad)
        else
            fac=0.0d0
        endif
        trial_energy=trial_energy+0.25d0*bc*(1.0d-3)**2*xi*vol*fac
    enddo
    corr(i)=analytical_energy/trial_energy
enddo

src=nint(100.0d0/dx)+1
probe=nint(350.0d0/dx)+1
u=0.0d0
v=0.0d0
a=0.0d0

do step=1,nt
    time(step)=step*dt
    source_acc=source_amplitude*(1.0d0-2.0d0*(pi*fc*(time(step)-t0))**2)* &
        dexp(-(pi*fc*(time(step)-t0))**2)
    force=0.0d0
    do i=1,nall
        do k=1,nfamily(i)
            j=family(i,k)
            xi=dabs(x(j)-x(i))
            eta=(x(j)+u(j))-(x(i)+u(i))
            stretch=(dabs(eta)-xi)/xi
            if(xi<=delta-rad)then
                fac=1.0d0
            elseif(xi<=delta+rad)then
                fac=(delta+rad-xi)/(2.0d0*rad)
            else
                fac=0.0d0
            endif
            scr=0.5d0*(corr(i)+corr(j))
            force(i)=force(i)+bc*stretch*vol*scr*fac*dsign(1.0d0,eta)
        enddo
    enddo
    a=force/rho
    a(src)=a(src)+source_acc
    ! Same one-point velocity-proportional dashpot form as the slope model.
    a(nphys+1)=a(nphys+1)-cwave*v(nphys+1)/dx
    if(absorb_right) a(nphys+2)=a(nphys+2)-cwave*v(nphys+2)/dx
    v=v+a*dt
    u=u+v*dt
    source_hist(step)=source_acc
    probe_u(step)=u(probe)
    probe_v(step)=v(probe)
    probe_a(step)=a(probe)
enddo

open(10,file='probe.csv',status='replace')
write(10,'(A)') 'time,source_acc,probe_u,probe_v,probe_a'
do step=1,nt
    write(10,'(5(ES16.8,:,","))') time(step),source_hist(step),probe_u(step),probe_v(step),probe_a(step)
enddo
close(10)

open(11,file='metadata.txt',status='replace')
write(11,'(A,A)') 'right_boundary=',trim(mode)
write(11,'(A,ES16.8)') 'wave_speed=',cwave
write(11,'(A,ES16.8)') 'source_x=',x(src)
write(11,'(A,ES16.8)') 'probe_x=',x(probe)
write(11,'(A,ES16.8)') 'length=',length
close(11)

end program boundary_1d
