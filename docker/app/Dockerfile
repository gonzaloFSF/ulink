# Base on nrel/energyplus from Nicholas Long but using
ARG UBUNTU_BASE=22.04

FROM ubuntu:$UBUNTU_BASE

ARG ENERGYPLUS_VERSION=23.2.0
ARG ENERGYPLUS_SHA=7636e6b3e9
ARG ENERGYPLUS_INSTALL_VERSION=23-2-0
ARG ENERGYPLUS_TAG=v23.2.0
ARG UBUNTU_BASE=22.04

ENV ENERGYPLUS_VERSION=$ENERGYPLUS_VERSION
ENV ENERGYPLUS_TAG=$ENERGYPLUS_TAG
ENV ENERGYPLUS_SHA=$ENERGYPLUS_SHA
ENV UBUNTU_BASE=$UBUNTU_BASE

# This should be x.y.z, but EnergyPlus convention is x-y-z
ENV ENERGYPLUS_INSTALL_VERSION=$ENERGYPLUS_INSTALL_VERSION

# Downloading from GitHub
# e.g. https://github.com/NREL/EnergyPlus/releases/download/v22.1.0/EnergyPlus-22.1.0-ed759b17ee-Linux-Ubuntu20.04-x86_64.tar.gz
ENV ENERGYPLUS_DOWNLOAD_BASE_URL https://github.com/NREL/EnergyPlus/releases/download/$ENERGYPLUS_TAG
ENV ENERGYPLUS_DOWNLOAD_BASENAME EnergyPlus-$ENERGYPLUS_VERSION-$ENERGYPLUS_SHA-Linux-Ubuntu$UBUNTU_BASE-x86_64
ENV ENERGYPLUS_DOWNLOAD_FILENAME $ENERGYPLUS_DOWNLOAD_BASENAME.tar.gz
ENV ENERGYPLUS_DOWNLOAD_URL $ENERGYPLUS_DOWNLOAD_BASE_URL/$ENERGYPLUS_DOWNLOAD_FILENAME

ENV SIMDATA_DIR=/var/simdata

# Download
RUN apt-get update \
    && apt-get install -y ca-certificates curl libx11-6 libexpat1 python3 python3-pip $(["$UBUNTU_BASE" = "22.04"] && echo -n "libmd0") \
    && rm -rf /var/lib/apt/lists/* \
    && curl -SLO $ENERGYPLUS_DOWNLOAD_URL

# Unzip

RUN tar -zxvf $ENERGYPLUS_DOWNLOAD_FILENAME \
    && cd $ENERGYPLUS_DOWNLOAD_BASENAME \
    && chmod +x energyplus \
    && ln -s energyplus EnergyPlus

RUN mkdir -p $SIMDATA_DIR/energyplus \
    && cd $ENERGYPLUS_DOWNLOAD_BASENAME \
    && cp ExampleFiles/1ZoneUncontrolled.idf $SIMDATA_DIR \
    && cp ExampleFiles/PythonPluginCustomOutputVariable.idf $SIMDATA_DIR \
    && cp ExampleFiles/PythonPluginCustomOutputVariable.py $SIMDATA_DIR

# Remove datasets to slim down the EnergyPlus folder
RUN rm ${ENERGYPLUS_DOWNLOAD_BASENAME}.tar.gz \
    && cd $ENERGYPLUS_DOWNLOAD_BASENAME \
    && rm -rf DataSets Documentation ExampleFiles WeatherData MacroDataSets PostProcess/convertESOMTRpgm \
    PostProcess/EP-Compare PreProcess/FMUParser PreProcess/ParametricPreProcessor PreProcess/IDFVersionUpdater


ENV ENERGYPLUS_DOWNLOAD_BASENAME EnergyPlus-$ENERGYPLUS_VERSION-$ENERGYPLUS_SHA-Linux-Ubuntu$UBUNTU_BASE-x86_64
ENV SIMDATA_DIR=/var/simdata

ARG DEBIAN_FRONTEND=noninteractive
RUN apt clean && apt-get update
# Install prerequisites
RUN apt-get install -y \
	python3 \
	python3-pip \
	python3-venv \
  wget \
  git \
  awscli \
  zip \
  default-jre \
  pkg-config \
  libhdf5-dev \
  && apt-get autoremove -y \
  && rm -rf /var/lib/apt/lists/*


ENV PYTHONPATH=/$ENERGYPLUS_DOWNLOAD_BASENAME:/app


RUN update-alternatives --install "/usr/bin/python" "python" "$(which python3)" 1

ARG SIAPI_REPOSITORY=https://github.com/gonzaloFSF/siapi.git
WORKDIR /tmp/build

RUN pip3 install "git+${SIAPI_REPOSITORY}"

COPY . .

RUN pip3 install -e .
