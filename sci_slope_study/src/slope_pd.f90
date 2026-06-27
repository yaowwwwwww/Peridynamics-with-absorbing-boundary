program main

implicit none

integer ndivx, ndivy, totnode, nt, maxfam, nnum, cnode, i, j, tt, nbnd, totint, totbottom, tottop,tndivx,tndivy,numcrack,n,m,totxia,totzuo,totyou,totall
integer, parameter :: maxcrack = 10
!ndivx: Number of divisions in x direction - except boundary region
parameter(ndivx = 120)
!ndivy: Number of divisions in y direction - except boundary region
parameter(ndivy = 100)
!ndivx: Number of divisions in x direction - except boundary region
parameter(tndivx =80)
!ndivy: Number of divisions in y direction - except boundary region
parameter(tndivy =80)
!nbnd: Number of divisions in the boundary region
parameter(nbnd =1)
!totnode: Total number of material points
parameter (totnode = ndivx*ndivy)
!nt: Total number of time step
parameter(nt =200000)
!maxfam: Maximum number of material points inside a horizon of a material point
parameter(maxfam = 100)

real *8 length,width, dx, delta, thick, dens, emod, pratio, area, vol, bc  
real *8 sedload1, sedload2, dt, totime, ctime, idist, fac, radij, nlength, dforce1, dforce2 
real *8 crlength, scr0, pi, tmpdx, tmpvol, tmpcx, tmpcy, tmpux, tmpuy, dmgpar1, dmgpar2, theta 
real *8 scx, scy, scr, bond_stretch, vs, vp, output_acc_g
real *8 length_top, length_bottom, height, coord_y, current_length
real *8 xi, xcnode, d,x1, y1, y2,x2,fc,t0
real *8 acc1x(nt,1), acc1y(nt,2),acc2x(nt,1),acc2y(nt,1)
real *8 acc3x(nt,1),acc3y(nt,1),acc4x(nt,1),acc4y(nt,1),acc5x(nt,1),acc5y(nt,1),acc6x(nt,1),acc6y(nt,1)
real *8 acc7x(nt,1),acc7y(nt,1),acc8x(nt,1),acc8y(nt,1),acc9x(nt,1),acc9y(nt,1),acc10x(nt,1),acc10y(nt,1)
real *8 acc11x(nt,1),acc11y(nt,1),acc12x(nt,1),acc12y(nt,1),acc13x(nt,1),acc13y(nt,1),acc14x(nt,1),acc14y(nt,1)
real *8 acc15x(nt,1),acc15y(nt,1),acc16x(nt,1),acc16y(nt,1)
real *8 coord(totnode,2), pforce(totnode,2), pforceold(totnode,2), bforce(totnode,2), stendens(totnode,2)
real *8 fncst(totnode,2), disp(totnode,2), vel(totnode,2), velhalfold(totnode,2), velhalf(totnode,2)
real *8 acc(totnode,2), massvec(totnode,2), enddisp(nt,1), endtime(nt,1), dmg(totnode,1),r(2,2),pdtime(nt,1)
real *8 peak_abs_ax(totnode), peak_abs_ay(totnode), peak_umag(totnode)
real *8 oldvel(totnode,2), oldacc(totnode,2)
real *8 tolerance,cross_i,cross_cnode,center_x,center_y,radius,dist_i,dist_cnode,acc_g
real *8 input_scale, damage_threshold, jx1(maxcrack), jy1(maxcrack), jx2(maxcrack), jy2(maxcrack)
real *8 xmin, xmax, ymin, ymax, source_x, source_y, source_radius, source_distance
integer numfam(totnode,1), pointfam(totnode,1), nodefam(10000000,1), fail(totnode,maxfam),dnumber(nt,1)
integer tensile_breaks(nt), compressive_breaks(nt)

integer n_acc_data, iostat_val, data_count,count_dmg, nsteps, snapshot_interval, njoints, acc_idx, current_ndivx
integer new_tensile_breaks, new_compressive_breaks
real(8), allocatable :: time_data(:), acc_data(:)
real(8) :: alpha, t1, t2, a1, a2
character(len=100) :: filename, input_file, config_file, case_name, snapshot_file
logical :: file_exists, break_in_compression, use_viscous_boundary, localized_source
namelist /case_config/ case_name, nsteps, input_scale, damage_threshold, scr0, snapshot_interval, &
    break_in_compression, input_file, use_viscous_boundary, localized_source, source_x, source_y, source_radius

pi = dacos(-1.0d0)

case_name = 'unnamed'
nsteps = nt
input_scale = 1.0d0
damage_threshold = 0.5d0
snapshot_interval = 10000
break_in_compression = .false.
use_viscous_boundary = .true.
localized_source = .false.
source_x = 0.0d0
source_y = 0.0d0
source_radius = 1.0d0
input_file = 'wolong20-40.txt'
config_file = 'case.in'
call get_command_argument(1, config_file)
if (len_trim(config_file) == 0) config_file = 'case.in'

do i = 1, totnode 
    !coord: Material point locations, 1:x-coord, 2:y-coord
	coord(i,1) = 0.0d0
	coord(i,2) = 0.0d0
    !numfam: Number of family members of each material point
	numfam(i,1) = 0
    !pointfam: index array to find the family members in nodefam array
	pointfam(i,1) = 0
    !pforce: total peridynamic force acting on a material point, 1:x-coord, 2:y-coord
	pforce(i,1) = 0.0d0
	pforce(i,2) = 0.0d0
    !pforceold: total peridynamic force acting on a material point in the previous time step
    !1:x-coord, 2:y-coord
	pforceold(i,1) = 0.0d0
	pforceold(i,2) = 0.0d0
    !bforce: body load acting on a material point, 1:x-coord, 2:y-coord
	bforce(i,1) = 0.0d0
	bforce(i,2) = 0.0d0
    !stendens: strain energy of a material point, 1:loading 1, 2:loading 2
	stendens(i,1) = 0.0d0
	stendens(i,2) = 0.0d0
    !fncst: surface correction factors of a material point, 1:loading 1, 2:loading 2
	fncst(i,1) = 1.0d0 
	fncst(i,2) = 1.0d0  
    !disp: displacement of a material point, 1:x-coord, 2:y-coord
	disp(i,1) = 0.0d0
	disp(i,2) = 0.0d0
    !vel: velocity of a material point, 1:x-coord, 2:y-coord
	vel(i,1) = 0.0d0
	vel(i,2) = 0.0d0
	oldvel(i,1) = 0.0d0
	oldvel(i,2) = 0.0d0
    !acc: acceleration of a material point, 1:x-coord, 2:y-coord 
	acc(i,1) = 0.0d0
	acc(i,2) = 0.0d0
    oldacc(i,1) = 0.0d0
	oldacc(i,2) = 0.0d0
    !massvec: massvector for adaptive dynamic relaxation, 1:x-coord, 2:y-coord
	!massvec(i,1) = 0.0d0
	!massvec(i,2) = 0.0d0
    !fail: Failure array
	do j = 1, maxfam
		fail(i,j) = 0
    enddo
    !dmg: Damage of a material point
	dmg(i,1) = 0.0d0
    peak_abs_ax(i) = 0.0d0
    peak_abs_ay(i) = 0.0d0
    peak_umag(i) = 0.0d0
enddo

do i = 1,nt
    !pdtime: time array for results
    pdtime(i,1) = 0.0d0
    dnumber(i,1)= 0
    tensile_breaks(i) = 0
    compressive_breaks(i) = 0
enddo

do i = 1, 1000000
    !nodefam: array containing family members of all material points
	nodefam(i,1) = 0
enddo

!length: Total length of the plate
length = 60.0d0
!width: Total width of the plate
width = 50.0d0
! 梯形参数
length_top = 30.0d0    ! 上底长
length_bottom = 40.0d0 ! 下底长
height = 40.0d0        ! 高

!dx: Spacing between material points
dx = length / ndivx
!delta: Horizon
delta = 3.015 * dx
!thick: Thickness of the plate
thick = dx
!dens: Density
dens = 2480.0d0
!emod: Elastic modulus
emod = 24.4d9
!pratio12 = Poisson's ratio
pratio = 1.0d0 / 4.0d0
!area: Cross-sectional area
area = dx * dx
!vol: Volume of a material point
vol = area * dx
!bc: Bond constant 
bc = 9.6d0 * emod / (pi * thick * (delta**3))
!sedload1: Strain energy density for the first loading
sedload1 = 9.0d0 / 16.0d0 * emod * 1.0d-6   
!sedload2: Strain energy density for the second loading
sedload2 = 9.0d0 / 16.0d0 * emod * 1.0d-6
!dt: Time interval
!dt =0.8d0*dsqrt(2.0d0*dens*dx/(pi*delta**2*dx*bc))!4.86d-5
dt =1.0d-4
print * ,dt
!totime: Total time
totime = nt * dt
!ctime: Current time
ctime = 0.0d0
!idist: Initial distance
idist = 0.0d0
!fac: Volume correction factor
fac = 0.0d0
!radij: Material point radius
radij = dx / 2.0d0
!nnum: Material point number
nnum = 0
!cnode: Current material point
cnode = 0
!Length of deformed bond
nlength  = 0.0d0
!dforce1: x component of the PD force between two material points
dforce1 = 0.0d0
!dforce1: y component of the PD force between two material points
dforce2 = 0.0d0
!scr0: Critical stretch
vs = dsqrt(emod / (2.0d0*dens*(1.0d0+pratio)))
vp = dsqrt(emod*(1.0d0-pratio) / ((1.0d0+pratio)*(1.0d0-2.0d0*pratio)*dens))
scr0 = 1.5d-4
!中心频率(hz)
fc = 10.0d0
!周期
t0 = 0.4d0
!tolerance=10.0d0*dx
!Initialization of fail flag array
!1 means no failure, 0 means failure of the PD bond
do i = 1,totnode
	do j = 1,maxfam
		fail(i,j) = 1
    enddo
enddo

open(31, file=trim(config_file), status='old', action='read', iostat=iostat_val)
if (iostat_val /= 0) then
    print *, 'ERROR: cannot open case configuration: ', trim(config_file)
    stop 2
endif
read(31, nml=case_config, iostat=iostat_val)
close(31)
if (iostat_val /= 0) then
    print *, 'ERROR: invalid case configuration: ', trim(config_file)
    stop 3
endif
if (nsteps < 1 .or. nsteps > nt) then
    print *, 'ERROR: nsteps must be between 1 and ', nt
    stop 4
endif

nnum = 0
!生成边坡
!生成矩形形状
do i=1,ndivy-tndivy
    do j=1,ndivx
        nnum = nnum + 1
        coord(nnum,1) = (-1.0d0 * length / 2.0d0) + (dx / 2.0d0) + (j-1) * dx
        coord(nnum,2) = (-1.0d0 * width / 2.0d0) + (dx / 2.0d0) + (i-1) * dx
    enddo
enddo
totxia = nnum
!生成梯形形状
do i = 1, tndivy
    ! 计算当前层的y坐标
    coord_y =  (dx / 2.0d0) + (i-1) * dx-15.0d0

    ! 计算当前层的x范围（线性插值）
    current_length = length_top + (length_bottom - length_top) * (width/2.0d0-coord_y ) / height

    ! 计算当前层的x方向分区数
    current_ndivx = nint(current_length / dx)

    ! 生成当前层的点
    do j = 1, current_ndivx
        nnum = nnum + 1
        coord(nnum, 1) = (-1.0d0*length / 2.0d0)+(dx / 2.0d0) + (j-1) * dx
        coord(nnum, 2) = coord_y
    enddo
enddo
totint=nnum

! 施加边界层
do i=1,nbnd
    do j=1,ndivx+2*nbnd
        nnum = nnum + 1
        coord(nnum,1) = (-1.0d0 * length / 2.0d0) - (dx / 2.0d0) + (j-1) * dx
        coord(nnum,2) = (-1.0d0 * width / 2.0d0) - (dx / 2.0d0) - (i-1) * dx
    enddo
enddo
totbottom=nnum

do i=1,ndivy
    do j=1,nbnd
        nnum = nnum + 1
        coord(nnum,1) = (-1.0d0 * length / 2.0d0) - (dx / 2.0d0) - (j-1) * dx
        coord(nnum,2) = (-1.0d0 * width / 2.0d0) + (dx / 2.0d0) + (i-1) * dx
    enddo
enddo
totzuo=nnum

do i=1,ndivy-tndivy
    do j=1,nbnd
        nnum = nnum + 1
        coord(nnum,1) = (1.0d0 * length / 2.0d0) + (dx / 2.0d0) + (j-1) * dx
        coord(nnum,2) = (-1.0d0 * width / 2.0d0) + (dx / 2.0d0) + (i-1) * dx
    enddo
enddo
totyou=nnum
totall=nnum

!Determination of material points inside the horizon of each material point
do i = 1,totall
    if (i.eq.1) then 
        pointfam(i,1) = 1
    else
        pointfam(i,1) = pointfam(i-1,1) + numfam(i-1,1)
    endif
    do j = 1,totall
        idist = dsqrt((coord(j,1) - coord(i,1))**2 + (coord(j,2) - coord(i,2))**2)
        if (i.ne.j) then
            if(idist.le.delta) then
                numfam(i,1) = numfam(i,1) + 1
                nodefam(pointfam(i,1)+numfam(i,1)-1,1) = j
            endif
        endif
    enddo
enddo

!Definition of the crack surface
!PD bonds penetrating through the crack surface are broken
! 使用叉积方法检查键是否穿过裂纹线，更准确和清晰
! 限制裂纹只在以裂纹线中点为圆心，半径为两点距离一半的圆内生效
open(32, file='joints.dat', status='old', action='read', iostat=iostat_val)
if (iostat_val /= 0) then
    print *, 'ERROR: cannot open joints.dat'
    stop 5
endif
read(32, *, iostat=iostat_val) njoints
if (iostat_val /= 0 .or. njoints < 0 .or. njoints > maxcrack) then
    print *, 'ERROR: invalid joint count in joints.dat'
    stop 6
endif
do n = 1, njoints
    read(32, *, iostat=iostat_val) jx1(n), jy1(n), jx2(n), jy2(n)
    if (iostat_val /= 0) stop 7
enddo
close(32)

do n = 1, njoints
    xmin = min(jx1(n), jx2(n)) - delta
    xmax = max(jx1(n), jx2(n)) + delta
    ymin = min(jy1(n), jy2(n)) - delta
    ymax = max(jy1(n), jy2(n)) + delta
    do i = 1, totint
        if (coord(i,1) < xmin .or. coord(i,1) > xmax .or. coord(i,2) < ymin .or. coord(i,2) > ymax) cycle
        do j = 1, numfam(i,1)
            cnode = nodefam(pointfam(i,1) + j - 1, 1)
            if (coord(cnode,1) < xmin .or. coord(cnode,1) > xmax .or. coord(cnode,2) < ymin .or. coord(cnode,2) > ymax) cycle
            cross_i = (jx2(n)-jx1(n))*(coord(i,2)-jy1(n)) - (jy2(n)-jy1(n))*(coord(i,1)-jx1(n))
            cross_cnode = (jx2(n)-jx1(n))*(coord(cnode,2)-jy1(n)) - (jy2(n)-jy1(n))*(coord(cnode,1)-jx1(n))
            if (cross_i * cross_cnode <= 0.0d0) fail(i,j) = 0
        enddo
    enddo
enddo


!Loading 1
do i = 1,totall
    disp(i,1) = 0.001d0 * coord(i,1)
    disp(i,2) = 0.0d0
enddo

do i = 1,totall
    stendens(i,1) = 0.0d0
    do j = 1,numfam(i,1)
        cnode = nodefam(pointfam(i,1)+j-1,1)
        idist = dsqrt((coord(cnode,1) - coord(i,1))**2 + (coord(cnode,2) - coord(i,2))**2)
        nlength = dsqrt((coord(cnode,1) + disp(cnode,1) - coord(i,1) - disp(i,1))**2 + (coord(cnode,2) + disp(cnode,2) - coord(i,2) - disp(i,2))**2)
        if (idist.le.delta-radij) then
            fac = 1.0d0
        elseif (idist.le.delta+radij) then
            fac = (delta+radij-idist)/(2.0d0*radij)
        else
            fac = 0.0d0
        endif
                       
        stendens(i,1) = stendens(i,1) + 0.5d0 * 0.5d0 * bc * ((nlength - idist) / idist)**2 * idist * vol * fac  
    enddo
    !Calculation of surface correction factor in x direction 
    !by finding the ratio of the analytical strain energy density value
    !to the strain energy density value obtained from PD Theory
    fncst(i,1) = sedload1 / stendens(i,1)
enddo
    
!Loading 2
do i = 1,totall
    disp(i,1) = 0.0d0
    disp(i,2) = 0.001d0 * coord(i,2)
enddo

do i = 1,totall
    stendens(i,2) = 0.0d0
    do j = 1,numfam(i,1)
        cnode = nodefam(pointfam(i,1)+j-1,1)
        idist = dsqrt((coord(cnode,1) - coord(i,1))**2 + (coord(cnode,2) - coord(i,2))**2)
        nlength = dsqrt((coord(cnode,1) + disp(cnode,1) - coord(i,1) - disp(i,1))**2 + (coord(cnode,2) + disp(cnode,2) - coord(i,2) - disp(i,2))**2)
        if (idist.le.delta-radij) then
            fac = 1.0d0
        elseif (idist.le.delta+radij) then
            fac = (delta+radij-idist)/(2.0d0*radij)
        else
            fac = 0.0d0
        endif   
                      
        stendens(i,2) = stendens(i,2) + 0.5d0 * 0.5d0 * bc * ((nlength - idist) / idist)**2 * idist * vol * fac 
    enddo
    !Calculation of surface correction factor in y direction 
    !by finding the ratio of the analytical strain energy density value
    !to the strain energy density value obtained from PD Theory
    fncst(i,2) = sedload2 / stendens(i,2)
enddo
    
!Initialization of displacements and velocities
do i = 1,totall
    disp(i,1) = 0.0d0
    disp(i,2) = 0.0d0  
    vel(i,1) = 0.0d0
    vel(i,2) = 0.0d0
enddo


! 读取加速度数据文件
filename = input_file
open(20, file=filename, status='old', action='read')

! 首先统计文件中的数据行数
n_acc_data = 0
do
    read(20, *, iostat=iostat_val) 
    if (iostat_val /= 0) exit
    n_acc_data = n_acc_data + 1
end do
    
! 分配数组
 allocate(time_data(n_acc_data), acc_data(n_acc_data))
    
! 重新读取文件，存储数据
rewind(20)
do i = 1, n_acc_data
    read(20, *) time_data(i), acc_data(i)
end do
close(20)
    
print *, 'Case: ', trim(case_name)
print *, 'Input records: ', n_acc_data
print *, 'Steps: ', nsteps, ' input scale: ', input_scale, ' critical stretch: ', scr0
print *, 'Compression bond breaking enabled: ', break_in_compression

!Time integration
acc_idx = 1
do tt = 1,nsteps
    count_dmg = 0
    new_tensile_breaks = 0
    new_compressive_breaks = 0
	if (mod(tt,1000) == 0 .or. tt == 1) write(*,*) 'step = ', tt, '/', nsteps
	ctime = tt * dt
    
    !acc_g = (1.0d0 - 2.0d0 * (pi * fc * (ctime - t0))**2.0d0) * exp(-1.0d0*(pi * fc * (ctime - t0))**2.0d0)
    ! 修改这里：从读取的数据中获取加速度
    ! 使用线性插值获取当前时间的加速度值
    if (ctime <= time_data(1)) then
        ! 如果时间在第一个数据点之前，使用第一个值
        acc_g = acc_data(1)
    else if (ctime >= time_data(n_acc_data)) then
        ! 如果时间在最后一个数据点之后，使用最后一个值
        acc_g = acc_data(n_acc_data)
    else
        do while (acc_idx < n_acc_data-1 .and. ctime > time_data(acc_idx+1))
            acc_idx = acc_idx + 1
        enddo
        t1 = time_data(acc_idx)
        t2 = time_data(acc_idx+1)
        a1 = acc_data(acc_idx)
        a2 = acc_data(acc_idx+1)
        alpha = (ctime - t1) / (t2 - t1)
        acc_g = a1 + alpha * (a2 - a1)
    end if
    acc_g = input_scale * acc_g
    
    !Application of dynamic loading.  The default is uniform horizontal base
    !excitation represented as an inertial body force.  For boundary-validation
    !runs, localized_source applies the same acceleration history only within a
    !small internal circular source region, so that a two-dimensional wave packet
    !propagates to the truncated boundaries.
    if (localized_source) then
        output_acc_g = 0.0d0
        do i =1,totall
            bforce(i,1)= 0.0d0
            bforce(i,2)= 0.0d0
            source_distance = dsqrt((coord(i,1)-source_x)**2 + (coord(i,2)-source_y)**2)
            if (source_distance <= source_radius) then
                bforce(i,1)= dens*acc_g
            endif
        enddo
    else
        output_acc_g = acc_g
        do i =1,totall
            bforce(i,1)= -1.0d0*dens*acc_g
            bforce(i,2)=  0.0d0
        enddo
    endif
    
    !$omp parallel do default(shared) schedule(static) &
    !$omp private(i,j,cnode,idist,nlength,fac,theta,scx,scy,scr,bond_stretch,dforce1,dforce2,dmgpar1,dmgpar2) &
    !$omp reduction(+:count_dmg,new_tensile_breaks,new_compressive_breaks)
    do i = 1,totall
        dmgpar1 = 0.0d0
        dmgpar2 = 0.0d0
        pforce(i,1) = 0.0d0
        pforce(i,2) = 0.0d0
        do j = 1,numfam(i,1)            
                cnode = nodefam(pointfam(i,1)+j-1,1)
                idist = dsqrt((coord(cnode,1) - coord(i,1))**2 + (coord(cnode,2) - coord(i,2))**2)
                nlength = dsqrt((coord(cnode,1) + disp(cnode,1) - coord(i,1) - disp(i,1))**2 + (coord(cnode,2) + disp(cnode,2) - coord(i,2) - disp(i,2))**2)
                bond_stretch = (nlength - idist) / idist
                !Volume correction
                if (idist.le.delta-radij) then
                    fac = 1.0d0
                elseif (idist.le.delta+radij) then
                    fac = (delta+radij-idist)/(2.0d0*radij)
                else
                    fac = 0.0d0
                endif
                if (dabs(coord(cnode,2) - coord(i,2)).le.1.0d-10) then 
                    theta = 0.0d0
                elseif (dabs(coord(cnode,1) - coord(i,1)).le.1.0d-10) then
                    theta = 90.0d0 * pi / 180.0d0
                else
                    theta = datan(dabs(coord(cnode,2) - coord(i,2)) / dabs(coord(cnode,1) - coord(i,1)))
                endif
                !Determination of the surface correction between two material points
                scx = (fncst(i,1) + fncst(cnode,1)) / 2.0d0
                scy = (fncst(i,2) + fncst(cnode,2)) / 2.0d0
                scr = 1.0d0 / (((dcos(theta))**2 / (scx)**2) + ((dsin(theta))**2 / (scy)**2))
                scr = dsqrt(scr)
                
                if (fail(i,j).eq.1) then
                    !Calculation of the peridynamic force in x and y directions 
                    !acting on a material point i due to a material point j
                    dforce1 = bc * (nlength - idist) / idist * vol * scr * fac * (coord(cnode,1) + disp(cnode,1) - coord(i,1) - disp(i,1)) / nlength             
                    dforce2 = bc * (nlength - idist) / idist * vol * scr * fac * (coord(cnode,2) + disp(cnode,2) - coord(i,2) - disp(i,2)) / nlength             
                else
                	dforce1 = 0.0d0
                    dforce2 = 0.0d0
                endif 
                pforce(i,1) = pforce(i,1) + dforce1             
                pforce(i,2) = pforce(i,2) + dforce2
                         
                if (fail(i,j).eq.1 .and. i <= totint .and. cnode <= totint) then
                    if (bond_stretch > scr0) then
                        fail(i,j) = 0
                        new_tensile_breaks = new_tensile_breaks + 1
                    elseif (break_in_compression .and. bond_stretch < -scr0) then
                        fail(i,j) = 0
                        new_compressive_breaks = new_compressive_breaks + 1
                    endif
                endif
                            
                dmgpar1 = dmgpar1 + fail(i,j) * vol * fac
                dmgpar2 = dmgpar2 + vol * fac             
        enddo
        !Calculation of the damage parameter
        dmg(i,1) = 1.0d0 - dmgpar1 / dmgpar2
        if(dmg(i,1)>damage_threshold)then
             count_dmg=count_dmg+1
        endif
    enddo
    !$omp end parallel do

    !$omp parallel do default(shared) private(i) schedule(static)
    do i = 1,totint
        !Calculation of acceleration of material point i
        acc(i,1) = (pforce(i,1) + bforce(i,1)) / dens
        acc(i,2) = (pforce(i,2) + bforce(i,2)) / dens
        
        !Calculation of velocity of material point i
        !by integrating the acceleration of material point i
        vel(i,1) = vel(i,1) + acc(i,1) * dt
        vel(i,2) = vel(i,2) + acc(i,2) * dt
    
        !Calculation of displacement of material point i
        !by integrating the velocity of material point i
        disp(i,1) = disp(i,1) + vel(i,1) * dt
        disp(i,2) = disp(i,2) + vel(i,2) * dt
    enddo
    !$omp end parallel do
    
    !$omp parallel do default(shared) private(i) schedule(static)
    do i=totint+1,totbottom
        !print * ,vel(i,1), vel(i,2)
        !Calculation of acceleration of material point i
        if (use_viscous_boundary) then
            acc(i,1) = (pforce(i,1) + bforce(i,1)-1.0d0*dens*vs*(vel(i,1))/dx) / dens  !- 2.0d0 * vel_g_x
            acc(i,2) = (pforce(i,2) + bforce(i,2)-1.0d0*dens*vp*(vel(i,2))/dx) / dens  !- 2.0d0 * vel_g_y
        else
            acc(i,1) = (pforce(i,1) + bforce(i,1)) / dens
            acc(i,2) = (pforce(i,2) + bforce(i,2)) / dens
        endif
        
        !print * ,acc(i,1), acc(i,2)
        !Calculation of velocity of material point i
        !by integrating the acceleration of material point i
        vel(i,1) = vel(i,1) + acc(i,1) * dt
        vel(i,2) = vel(i,2) + acc(i,2) * dt
    
        !Calculation of displacement of material point i
        !by integrating the velocity of material point i
        disp(i,1) = disp(i,1) + vel(i,1) * dt
        disp(i,2) = disp(i,2) + vel(i,2) * dt
    enddo
    !$omp end parallel do
    
    !$omp parallel do default(shared) private(i) schedule(static)
    do i=totbottom+1,totall
        !print * ,vel(i,1), vel(i,2)
        !Calculation of acceleration of material point i
        ! On vertical side boundaries, x is normal and y is tangential.
        if (use_viscous_boundary) then
            acc(i,1) = (pforce(i,1) + bforce(i,1)-1.0d0*dens*vp*vel(i,1)/dx) / dens
            acc(i,2) = (pforce(i,2) + bforce(i,2)-1.0d0*dens*vs*vel(i,2)/dx) / dens
        else
            acc(i,1) = (pforce(i,1) + bforce(i,1)) / dens
            acc(i,2) = (pforce(i,2) + bforce(i,2)) / dens
        endif
        
        !print * ,acc(i,1), acc(i,2)
        !Calculation of velocity of material point i
        !by integrating the acceleration of material point i
        vel(i,1) = vel(i,1) + acc(i,1) * dt
        vel(i,2) = vel(i,2) + acc(i,2) * dt
    
        !Calculation of displacement of material point i
        !by integrating the velocity of material point i
        disp(i,1) = disp(i,1) + vel(i,1) * dt
        disp(i,2) = disp(i,2) + vel(i,2) * dt
    enddo
    !$omp end parallel do

    !$omp parallel do default(shared) private(i) schedule(static)
    do i = 1,totint
        peak_abs_ax(i) = max(peak_abs_ax(i), dabs(acc(i,1) + output_acc_g))
        peak_abs_ay(i) = max(peak_abs_ay(i), dabs(acc(i,2)))
        peak_umag(i) = max(peak_umag(i), dsqrt(disp(i,1)**2 + disp(i,2)**2))
    enddo
    !$omp end parallel do
    
    dnumber(tt,1)=count_dmg
    tensile_breaks(tt) = new_tensile_breaks
    compressive_breaks(tt) = new_compressive_breaks
    pdtime(tt,1) = ctime
    acc1x(tt,1)=  acc(2480,1) + output_acc_g
    acc1y(tt,1)=  acc(2480,2)
    acc2x(tt,1)=  acc(3724,1) + output_acc_g
    acc2y(tt,1)=  acc(3724,2)
    acc3x(tt,1)=  acc(4904,1) + output_acc_g
    acc3y(tt,1)=  acc(4904,2)
    acc4x(tt,1)=  acc(6020,1) + output_acc_g
    acc4y(tt,1)=  acc(6020,2)
    acc5x(tt,1)=  acc(7072,1) + output_acc_g
    acc5y(tt,1)=  acc(7072,2)
    acc6x(tt,1)=  acc(8000,1) + output_acc_g
    acc6y(tt,1)=  acc(8000,2)
    
    acc7x(tt,1)=  acc(7990,1) + output_acc_g
    acc7y(tt,1)=  acc(7990,2)
    acc8x(tt,1)=  acc(7980,1) + output_acc_g
    acc8y(tt,1)=  acc(7980,2)
    acc9x(tt,1)=  acc(7970,1) + output_acc_g
    acc9y(tt,1)=  acc(7970,2)
    acc10x(tt,1)=  acc(7960,1) + output_acc_g
    acc10y(tt,1)=  acc(7960,2)
    acc11x(tt,1)=  acc(7950,1) + output_acc_g
    acc11y(tt,1)=  acc(7950,2)
    
    acc12x(tt,1)=  acc(7018,1) + output_acc_g
    acc12y(tt,1)=  acc(7018,2)
    acc13x(tt,1)=  acc(5962,1) + output_acc_g
    acc13y(tt,1)=  acc(5962,2)
    acc14x(tt,1)=  acc(4842,1) + output_acc_g
    acc14y(tt,1)=  acc(4842,2)
    acc15x(tt,1)=  acc(3658,1) + output_acc_g
    acc15y(tt,1)=  acc(3658,2)
    acc16x(tt,1)=  acc(2410,1) + output_acc_g
    acc16y(tt,1)=  acc(2410,2)

    if (snapshot_interval > 0) then
        if (mod(tt,snapshot_interval) == 0 .or. tt == nsteps) then
            write(snapshot_file,'("snapshot_",I6.6,".csv")') tt
            open(41,file=trim(snapshot_file),status='replace')
            write(41,'(A)') 'x,y,damage,ux,uy,umag,ax_absolute,ay'
            do i = 1,totint
                write(41,666) coord(i,1),coord(i,2),dmg(i,1),disp(i,1),disp(i,2), &
                    dsqrt(disp(i,1)**2+disp(i,2)**2),acc(i,1)+acc_g,acc(i,2)
            enddo
            close(41)
        endif
    endif
    
    !printing results to an output file
    !if (tt.eq.50000) then
    !    open(11,file = 'dmg50000.txt')
    !
    !    do i = 1,totint
    !        write(11, 111) coord(i, 1), coord(i, 2), dmg(i,1), disp(i,1), disp(i,2)
    !    enddo
    !
    !    close(11)
    !
    !    print *, "坐标已成功输出到 dmg50000.txt 文件中。"
    !    print *, "总点数: ", totint,totall
    !
    !endif
    !
    !if (tt.eq.60000) then
    !    open(11,file = 'dmg60000.txt')
    !
    !    do i = 1,totint
    !        write(11, 111) coord(i, 1), coord(i, 2), dmg(i,1), disp(i,1), disp(i,2)
    !    enddo
    !
    !    close(11)
    !
    !    print *, "坐标已成功输出到 dmg60000.txt 文件中。"
    !    print *, "总点数: ", totint,totall
    !
    !endif
    !
    !if (tt.eq.70000) then
    !    open(11,file = 'dmg70000.txt')
    !
    !    do i = 1,totint
    !        write(11, 111) coord(i, 1), coord(i, 2), dmg(i,1), disp(i,1), disp(i,2)
    !    enddo
    !
    !    close(11)
    !
    !    print *, "坐标已成功输出到 dmg70000.txt 文件中。"
    !    print *, "总点数: ", totint,totall
    !
    !endif
    !
    !
    !if (tt.eq.80000) then
    !    open(11,file = 'dmg80000.txt')
    !
    !    do i = 1,totint
    !        write(11, 111) coord(i, 1), coord(i, 2), dmg(i,1), disp(i,1), disp(i,2)
    !    enddo
    !
    !    close(11)
    !
    !    print *, "坐标已成功输出到 dmg80000.txt 文件中。"
    !    print *, "总点数: ", totint,totall
    !
    !endif
    !
    !if (tt.eq.90000) then
    !    open(11,file = 'dmg90000.txt')
    !
    !    do i = 1,totint
    !        write(11, 111) coord(i, 1), coord(i, 2), dmg(i,1), disp(i,1), disp(i,2)
    !    enddo
    !
    !    close(11)
    !
    !    print *, "坐标已成功输出到 dmg90000.txt 文件中。"
    !    print *, "总点数: ", totint,totall
    !
    !endif
    !
    !if (tt.eq.100000) then
    !    open(12,file = 'dmg100000.txt')
    !
    !    do i = 1,totint
    !        write(12, 111) coord(i, 1), coord(i, 2), dmg(i,1), disp(i,1), disp(i,2)
    !    enddo
    !
    !    close(12)
    !
    !    print *, "坐标已成功输出到 dmg100000.txt 文件中。"
    !    print *, "总点数: ", totint,totall
    !
    !endif
    !
    !if (tt.eq.125000) then
    !    open(13,file = 'dmg125000.txt')
    !
    !    do i = 1,totint
    !        write(13, 111) coord(i, 1), coord(i, 2), dmg(i,1), disp(i,1), disp(i,2)
    !    enddo
    !
    !    close(13)
    !
    !    print *, "坐标已成功输出到 dmg125000.txt 文件中。"
    !    print *, "总点数: ", totint,totall
    !
    !endif
    !
    !if (tt.eq.150000) then
    !    open(14,file = 'dmg150000.txt')
    !
    !    do i = 1,totint
    !        write(14, 111) coord(i, 1), coord(i, 2), dmg(i,1), disp(i,1), disp(i,2)
    !    enddo
    !
    !    close(14)
    !
    !    print *, "坐标已成功输出到 dmg150000.txt 文件中。"
    !    print *, "总点数: ", totint,totall
    !
    !endif
    !
    !if (tt.eq.175000) then
    !    open(15,file = 'dmg175000.txt')
    !
    !    do i = 1,totint
    !        write(15, 111) coord(i, 1), coord(i, 2), dmg(i,1), disp(i,1), disp(i,2)
    !    enddo
    !
    !    close(15)
    !
    !    print *, "坐标已成功输出到 dmg175000.txt 文件中。"
    !    print *, "总点数: ", totint,totall
    !
    !endif
    !
    !if (tt.eq.nt) then
    !    open(10,file = 'dmg200000.txt')
    !
    !    do i = 1,totint
    !        write(10, 111) coord(i, 1), coord(i, 2), dmg(i,1), disp(i,1), disp(i,2)
    !    enddo
    !
    !    close(10)
    !
    !    print *, "坐标已成功输出到 dmg200000.txt 文件中。"
    !    print *, "总点数: ", totint,totall
    !
    !endif
    
    !! 从50000步到60000步，每隔50步输出一次
    !if (tt >= 130000 .and. tt <= 131000) then
    !    if (mod(tt, 20) == 0) then
    !        ! 生成文件名
    !        write(filename, '(A,I6.6,A)') 'dmg_', tt, '.txt'
    !    
    !        open(11, file=filename)
    !    
    !        do i = 1, totint
    !            write(11, 111) coord(i, 1), coord(i, 2), dmg(i,1), disp(i,1), disp(i,2)
    !        enddo
    !    
    !        close(11)
    !    
    !        print *, "时间步 ", tt, " 的数据已输出到 ", trim(filename)
    !    endif
    !endif
enddo
!
open(11,file = 'monitors_face.csv',status='replace')
write(11,'(A)') 'time,ax1,ay1,ax2,ay2,ax3,ay3,ax4,ay4,ax5,ay5,ax6,ay6'
do i = 1,nsteps
    write(11, 222) pdtime(i,1),acc1x(i,1), acc1y(i,1),acc2x(i,1),acc2y(i,1),acc3x(i,1),acc3y(i,1),acc4x(i,1),acc4y(i,1),acc5x(i,1),acc5y(i,1),acc6x(i,1),acc6y(i,1)
enddo
close(11)

open(12,file = 'monitors_crest.csv',status='replace')
write(12,'(A)') 'time,ax1,ay1,ax6,ay6,ax7,ay7,ax8,ay8,ax9,ay9,ax10,ay10,ax11,ay11'
do i = 1,nsteps
    write(12, 333) pdtime(i,1),acc1x(i,1), acc1y(i,1),acc6x(i,1),acc6y(i,1),acc7x(i,1),acc7y(i,1),acc8x(i,1),acc8y(i,1),acc9x(i,1),acc9y(i,1),acc10x(i,1), acc10y(i,1),acc11x(i,1), acc11y(i,1)
enddo
close(12)

open(13,file = 'monitors_inside.csv',status='replace')
write(13,'(A)') 'time,ax1,ay1,ax16,ay16,ax15,ay15,ax14,ay14,ax13,ay13,ax12,ay12,ax11,ay11'
do i = 1,nsteps
    write(13, 333) pdtime(i,1),acc1x(i,1), acc1y(i,1),acc16x(i,1),acc16y(i,1),acc15x(i,1), acc15y(i,1),acc14x(i,1),acc14y(i,1),acc13x(i,1),acc13y(i,1),acc12x(i,1),acc12y(i,1),acc11x(i,1), acc11y(i,1)
enddo
close(13)

open(14,file = 'damage_count.csv',status='replace')
write(14,'(A)') 'time,damaged_points'
do i = 1,nsteps
    write(14, 444) pdtime(i,1),dnumber(i,1)
enddo
close(14)

open(15,file = 'new_bond_breaks.csv',status='replace')
write(15,'(A)') 'time,tensile_directed_bonds,compressive_directed_bonds'
do i = 1,nsteps
    write(15, 555) pdtime(i,1),tensile_breaks(i),compressive_breaks(i)
enddo
close(15)

open(16,file = 'field_peaks.csv',status='replace')
write(16,'(A)') 'x,y,peak_abs_ax,peak_abs_ay,peak_umag,final_damage,final_ux,final_uy'
do i = 1,totint
    write(16, 666) coord(i,1),coord(i,2),peak_abs_ax(i),peak_abs_ay(i),peak_umag(i), &
        dmg(i,1),disp(i,1),disp(i,2)
enddo
close(16)

111 format(e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5)
222 format(e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5)
333 format(e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5,',',e12.5)
444 format(e12.5,',',I10)
555 format(e12.5,',',I12,',',I12)
666 format(e12.5,7(',',e12.5))
end program main
