using System;
using System.Collections.Generic;
using Antmicro.Renode.Core;
using Antmicro.Renode.Peripherals;
using Antmicro.Renode.Peripherals.Bus;
using Antmicro.Renode.Peripherals.CPU;
namespace Antmicro.Renode.Peripherals.Miscellaneous
{
    // Isolated logical PIO + NOR backing. Explicit service events, never a physical clock.
    // Frame subset from pinned Blackwall candidate; not the production board.
    public sealed class G2MspiNor : IDoubleWordPeripheral, IKnownSize
    {
        public long Size => 0x400;
        private readonly byte[] data=new byte[8192];
        private readonly Queue<uint> rx=new Queue<uint>();
        private readonly List<byte> tx=new List<byte>();
        private uint ctrl, cfg, address, instruction, ctl1, irqEnable, irqStatus;
        private readonly IMachine machine;
        private uint dmaTarget,dmaDevice,dmaCount,dmaConfig,dmaStatus;
        private bool dmaReady;
        public void EstablishDmaFixture(){if(!ready)throw new InvalidOperationException("not ready");dmaReady=true;}
        public GPIO IRQ21 { get; private set; }
        private void UpdateIrq(){IRQ21.Set((irqEnable&irqStatus&0x41)!=0);}
        private bool ready, four, wel, transfer, pending;
        private uint op, count, target;
        private const uint Start=0x1000;
        public G2MspiNor(IMachine machine){this.machine=machine;IRQ21=new GPIO();for(int i=0;i<data.Length;i++)data[i]=255;}
        private void Reject(long offset)
        {
            Console.WriteLine("G2_MSPI_REJECT offset={0:X}",offset);
            throw new CpuAbortException("unqualified MSPI transaction");
        }
        public void EstablishFixtureReady(){ready=true;}
        private bool Span(uint a,uint n){return n>0 && a>=Start && (ulong)a+n<=Start+(uint)data.Length;}
        public uint ReadDoubleWord(long offset)
        {
            switch(offset){
                case 0:return ctrl;
                case 0x100:if(dmaReady)return dmaConfig;break;
                case 0x104:if(dmaReady)return dmaStatus;break;
                case 0x108:if(dmaReady)return dmaTarget;break;
                case 0x10c:if(dmaReady)return dmaDevice;break;
                case 0x110:if(dmaReady)return dmaCount;break;
                case 0x200:return irqEnable;
                case 0x204:return irqStatus;
                case 0x18:return (uint)((tx.Count+3)/4);
                case 0x1c:return (uint)rx.Count;
                case 0x14:if(rx.Count>0)return rx.Dequeue();break;
            }
            Reject(offset);return 0;
        }
        public void WriteDoubleWord(long offset,uint value)
        {
            if(!ready){Reject(offset);return;}
            if(offset==0x200 || offset==0x208 || offset==0x20c){
                if((value&~0x41u)!=0){Reject(offset);return;}
                if(offset==0x200)irqEnable=value;else if(offset==0x208)irqStatus&=~value;else irqStatus|=value;
                UpdateIrq();return;
            }
            if(offset>=0x100 && offset<=0x110){
                if(!dmaReady||transfer||pending||rx.Count!=0||(dmaStatus&1)!=0){Reject(offset);return;}
                switch(offset){
                    case 0x108:dmaTarget=value;return;
                    case 0x10c:dmaDevice=value;return;
                    case 0x110:if(value>=1&&value<=64){dmaCount=value;return;}break;
                    case 0x100:
                        if(value==0){dmaConfig=0;dmaStatus=0;return;}
                        // Conservative aligned SYSRAM-only fixture, not all silicon capabilities.
                        if(value==3 && dmaTarget%4==0 && dmaCount%4==0 && dmaTarget>=0x20080000 && (ulong)dmaTarget+dmaCount<=0x20380000 && Span(dmaDevice,dmaCount)){
                            dmaConfig=value;dmaStatus=1;return;
                        }break;
                }
                Reject(offset);return;
            }
            if((dmaStatus&1)!=0){Reject(offset);return;}
            if(offset==0x10){
                if(!transfer||op!=2||tx.Count>=count){Reject(offset);return;}
                for(int i=0;i<4 && tx.Count<count;i++)tx.Add((byte)(value>>(8*i)));
                return;
            }
            if(transfer || rx.Count!=0){Reject(offset);return;}
            switch(offset){
                case 4:ctl1=value;return;
                case 8:address=value;return;
                case 0xc:instruction=value;return;
                case 0x84:cfg=value;return;
                case 0:
                    if(value==2){ctrl&=~2u;return;}
                    uint n=value>>16;
                    bool normal=cfg==0x3010061;
                    bool control=normal && value==0xc1 && (instruction==6||instruction==4||instruction==0xb7);
                    bool status=normal && value==0x10441 && instruction==5;
                    bool program=normal && instruction==2 && (value&0xffff)==0xe1 && n>=1 && n<=256 && four && wel && ctl1==0 && Span(address,1);
                    bool erase=normal && instruction==0x20 && value==0xe1 && four && wel && ctl1==0 && Span(address&~0xfffu,4096);
                    bool read=(cfg&~0x1c00000u)==0x10861 && instruction==0x6c && (value&0xffff)==0x461 && ctl1==5 && n>=1 && n<=64 && Span(address,n);
                    if((pending&&!status)||!(control||status||program||erase||read)){Reject(offset);return;}
                    op=instruction;count=n;target=address;tx.Clear();transfer=true;ctrl=(value&~7u)|4u;return;
            }
            Reject(offset);
        }
        public void ServiceTransfer()
        {
            if(!transfer)throw new InvalidOperationException("no pending transfer");
            if(op==2 && tx.Count!=count)throw new InvalidOperationException("incomplete TX");
            if(op==0xb7)four=true;
            else if(op==6)wel=true;
            else if(op==4)wel=false;
            else if(op==5)rx.Enqueue(0x40u|(wel?2u:0u)|(pending?1u:0u));
            else if(op==2||op==0x20){pending=true;flashOp=op;flashTarget=target;flashBytes=tx.ToArray();}
            else if(op==0x6c){
                for(uint i=0;i<count;i+=4){
                    uint v=0;for(uint j=0;j<4 && i+j<count;j++)v|=(uint)data[(int)(target-Start+i+j)]<<(int)(8*j);
                    rx.Enqueue(v);
                }
            }
            transfer=false;ctrl=(ctrl&~7u)|2u;tx.Clear();irqStatus|=1;UpdateIrq();
        }
        public void ServiceDma(){
            if(!dmaReady||dmaStatus!=1)throw new InvalidOperationException("no DMA pending");
            for(uint i=0;i<dmaCount;i+=4){
                uint value=0;
                for(uint j=0;j<4;j++)value|=(uint)data[(int)(dmaDevice-Start+i+j)]<<(int)(8*j);
                machine.SystemBus.WriteDoubleWord((ulong)dmaTarget+i,value);
            }
            dmaStatus=2;irqStatus|=0x40;UpdateIrq();
        }
        private uint flashOp,flashTarget;
        private byte[] flashBytes;
        public void CommitFlash()
        {
            if(!pending||transfer)throw new InvalidOperationException("no committable operation");
            if(flashOp==2){
                uint page=flashTarget&~255u;
                for(uint i=0;i<flashBytes.Length;i++)data[(int)(page+((flashTarget+i)&255u)-Start)]&=flashBytes[i];
            }else{
                int pos=(int)((flashTarget&~0xfffu)-Start);for(int i=0;i<4096;i++)data[pos+i]=255;
            }
            pending=false;wel=false;flashBytes=null;
        }
        public void Reset(){ready=four=wel=transfer=pending=false;ctrl=cfg=address=instruction=ctl1=0;rx.Clear();tx.Clear();flashBytes=null;irqEnable=irqStatus=0;dmaReady=false;dmaTarget=dmaDevice=dmaCount=dmaConfig=dmaStatus=0;UpdateIrq();}
    }
}
